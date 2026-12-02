from pathlib import Path
import duckdb


def _find_root():
    here = Path(__file__).resolve().parent
    for folder in [here, *here.parents]:
        if (folder / "requirements.txt").exists():
            return folder
    raise FileNotFoundError("project root not found")


RESOLVE_SQL = (_find_root() / "sql" / "03_target" / "create_resolved_view.sql").read_text()


def make_db():
    """A fresh in-memory database with an empty staging.members table."""
    con = duckdb.connect(":memory:")
    con.execute("CREATE SCHEMA staging")
    con.execute("""
        CREATE TABLE staging.members (
            source_country   VARCHAR,
            source_member_id VARCHAR,
            member_name      VARCHAR,
            tier_code        VARCHAR,
            account_type     VARCHAR,
            date_of_birth    DATE,
            enrollment_date  DATE,
            flight_date      DATE,
            age              INTEGER,
            stale_member     BOOLEAN,
            load_ts          TIMESTAMP
        )
    """)
    return con


def run_resolve_view(con):
    """Run the real production dedup SQL against this database."""
    cleaned = "\n".join(line.split("--")[0] for line in RESOLVE_SQL.splitlines())
    for stmt in cleaned.split(";"):
        if stmt.strip():
            con.execute(stmt)


def test_mike_resolves_to_latest_flight_country():
    con = make_db()
    con.execute("""
        INSERT INTO staging.members
            (source_country, source_member_id, member_name, tier_code, account_type,
             date_of_birth, enrollment_date, flight_date, age, stale_member, load_ts)
        VALUES
            ('USA','1','Mike','GLD',NULL,NULL,NULL,DATE '2021-12-30',NULL,NULL,NULL),
            ('AUS','1','Mike','PLT',NULL,NULL,NULL,DATE '2022-08-01',NULL,NULL,NULL)
    """)
    run_resolve_view(con)
    rows = con.execute("""
        SELECT source_country, tier_code
        FROM staging.resolved_members
        WHERE member_name = 'Mike'
    """).fetchall()
    assert rows == [('AUS', 'PLT')]   # the later flight wins


def test_each_member_appears_once():
    con = make_db()
    con.execute("""
        INSERT INTO staging.members
            (source_country, source_member_id, member_name, tier_code, account_type,
             date_of_birth, enrollment_date, flight_date, age, stale_member, load_ts)
        VALUES
            ('USA','1','Mike','GLD',NULL,NULL,NULL,DATE '2021-12-30',NULL,NULL,NULL),
            ('AUS','1','Mike','PLT',NULL,NULL,NULL,DATE '2022-08-01',NULL,NULL,NULL),
            ('IND','1','Vikas','SLV',NULL,NULL,NULL,DATE '2022-06-15',NULL,NULL,NULL)
    """)
    run_resolve_view(con)
    count = con.execute("SELECT COUNT(*) FROM staging.resolved_members").fetchone()[0]
    assert count == 2   # Mike once, Vikas once


def test_name_matching_ignores_case_and_spaces():
    con = make_db()
    con.execute("""
        INSERT INTO staging.members
            (source_country, source_member_id, member_name, tier_code, account_type,
             date_of_birth, enrollment_date, flight_date, age, stale_member, load_ts)
        VALUES
            ('USA','1','mike ','GLD',NULL,NULL,NULL,DATE '2021-12-30',NULL,NULL,NULL),
            ('AUS','1',' MIKE','PLT',NULL,NULL,NULL,DATE '2022-08-01',NULL,NULL,NULL)
    """)
    run_resolve_view(con)
    count = con.execute("SELECT COUNT(*) FROM staging.resolved_members").fetchone()[0]
    assert count == 1   # same member despite case and spaces