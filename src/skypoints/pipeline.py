"""End-to-end SkyPoints pipeline: raw -> staging -> target, plus redemptions
and validations. Run via: python run_pipeline.py
"""

from pathlib import Path
from datetime import date, datetime

import duckdb
import pandas as pd

from skypoints.transform import standardize_aus, standardize_usa, standardize_ind
from skypoints.derive import compute_age, is_stale
from skypoints.validate import run_checks, print_report


def find_project_root(marker="requirements.txt"):
    start = Path(__file__).resolve().parent
    for folder in [start, *start.parents]:
        if (folder / marker).exists():
            return folder
    raise FileNotFoundError(f"Could not find project root (no {marker})")


def run_sql_script(con, sql_text):
    cleaned = "\n".join(line.split("--")[0] for line in sql_text.splitlines())
    for statement in cleaned.split(";"):
        if statement.strip():
            con.cursor().execute(statement)


def _sql(root, *parts):
    return root.joinpath("sql", *parts).read_text()


# ---- Stage 1: raw ----------------------------------------------------------
def load_raw(con, root):
    run_sql_script(con, _sql(root, "01_raw", "create_raw_tables.sql"))
    raw_dir = root / "data" / "raw"
    ts = datetime.now()

    aus = pd.read_csv(raw_dir / "AUS.csv", dtype=str).rename(columns={
        "Unique ID": "unique_id", "Member Name": "member_name", "Tier Type": "tier_type",
        "Date of Birth": "date_of_birth", "Date of Enrollment": "date_of_enrollment",
        "Date of Flight": "date_of_flight"})
    aus["source_country"], aus["source_file"], aus["load_ts"] = "AUS", "AUS.csv", ts
    aus = aus[["unique_id", "member_name", "tier_type", "date_of_birth",
               "date_of_enrollment", "date_of_flight",
               "source_country", "source_file", "load_ts"]]

    usa = pd.read_excel(raw_dir / "USA.xlsx", dtype=str).rename(columns={
        "ID": "id", "Name": "name", "TierCode": "tier_code",
        "EnrollmentDate": "enrollment_date", "FlightDate": "flight_date"})
    usa["source_country"], usa["source_file"], usa["load_ts"] = "USA", "USA.xlsx", ts
    usa = usa[["id", "name", "tier_code", "enrollment_date", "flight_date",
               "source_country", "source_file", "load_ts"]]

    ind = pd.read_excel(raw_dir / "IND.xlsx", dtype=str).rename(columns={
        "ID": "id", "Name": "name", "DOB": "dob", "TierCode": "tier_code",
        "EnrollmentDate": "enrollment_date",
        "Individual or Corporate": "individual_or_corporate", "Flight Date": "flight_date"})
    ind["source_country"], ind["source_file"], ind["load_ts"] = "IND", "IND.xlsx", ts
    ind = ind[["id", "name", "dob", "tier_code", "enrollment_date",
               "individual_or_corporate", "flight_date",
               "source_country", "source_file", "load_ts"]]

    for table, df in [("raw.aus_members", aus), ("raw.usa_members", usa), ("raw.ind_members", ind)]:
        con.cursor().execute(f"DELETE FROM {table}")
        cur = con.cursor()
        cur.register("df", df)
        cur.execute(f"INSERT INTO {table} SELECT * FROM df")


# ---- Stage 2: staging ------------------------------------------------------
def build_staging(con, root):
    run_sql_script(con, _sql(root, "02_staging", "create_staging_table.sql"))
    aus_raw = con.cursor().execute("SELECT * FROM raw.aus_members").df()
    usa_raw = con.cursor().execute("SELECT * FROM raw.usa_members").df()
    ind_raw = con.cursor().execute("SELECT * FROM raw.ind_members").df()

    staged = pd.concat(
        [standardize_aus(aus_raw), standardize_usa(usa_raw), standardize_ind(ind_raw)],
        ignore_index=True)
    cols = ", ".join(staged.columns)

    con.cursor().execute("DELETE FROM staging.members")
    cur = con.cursor()
    cur.register("staged", staged)
    cur.execute(f"INSERT INTO staging.members ({cols}) SELECT {cols} FROM staged")


# ---- Stage 3: derived columns ----------------------------------------------
def add_derived(con, as_of):
    def to_date(x):
        if pd.isna(x):
            return None
        return x.date() if hasattr(x, "date") else x

    rows = con.cursor().execute(
        "SELECT source_country, source_member_id, date_of_birth, flight_date "
        "FROM staging.members").df()
    updates = pd.DataFrame({
        "source_country": rows["source_country"],
        "source_member_id": rows["source_member_id"],
        "age": [compute_age(to_date(d), as_of) for d in rows["date_of_birth"]],
        "stale_member": [is_stale(to_date(f), as_of) for f in rows["flight_date"]],
    })
    cur = con.cursor()
    cur.register("updates", updates)
    cur.execute("""
        UPDATE staging.members AS m
        SET age = u.age, stale_member = u.stale_member
        FROM updates AS u
        WHERE m.source_country = u.source_country
          AND m.source_member_id = u.source_member_id
    """)


# ---- Stage 4: target -------------------------------------------------------
def build_target(con, root):
    run_sql_script(con, _sql(root, "03_target", "create_target_tables.sql"))
    run_sql_script(con, _sql(root, "03_target", "create_resolved_view.sql"))
    run_sql_script(con, _sql(root, "03_target", "load_target_tables.sql"))


# ---- Stage 5: redemptions --------------------------------------------------
def build_redemptions(con, root):
    run_sql_script(con, _sql(root, "04_redemptions", "create_redemptions_table.sql"))
    json_path = (root / "data" / "raw" / "redemptions.json").as_posix()
    flatten = _sql(root, "04_redemptions", "flatten_redemptions.sql").format(json_path=json_path)
    con.cursor().execute("DELETE FROM staging.redemptions")
    run_sql_script(con, flatten)
    run_sql_script(con, _sql(root, "04_redemptions", "create_member_redemptions_view.sql"))


# ---- Orchestrator ----------------------------------------------------------
def run_pipeline(db_path=None, as_of=None, show_report=True):
    root = find_project_root()
    db_path = db_path or (root / "skypoints.duckdb")
    as_of = as_of or date.today()

    con = duckdb.connect(str(db_path))
    try:
        print("1/6 Loading raw ...");             load_raw(con, root)
        print("2/6 Building staging ...");         build_staging(con, root)
        print(f"3/6 Deriving (as of {as_of}) ..."); add_derived(con, as_of)
        print("4/6 Building target ...");           build_target(con, root)
        print("5/6 Flattening redemptions ...");    build_redemptions(con, root)
        print("6/6 Validating ...")
        results = run_checks(con)
        if show_report:
            print_report(results)
    finally:
        con.close()
    return results