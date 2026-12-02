import duckdb
from skypoints.validate import run_checks


def make_db():
    """In-memory database with empty staging.members and raw.aus_members tables."""
    con = duckdb.connect(":memory:")
    con.execute("CREATE SCHEMA staging")
    con.execute("CREATE SCHEMA raw")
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
    con.execute("""
        CREATE TABLE raw.aus_members (
            unique_id          VARCHAR,
            member_name        VARCHAR,
            tier_type          VARCHAR,
            date_of_birth      VARCHAR,
            date_of_enrollment VARCHAR,
            date_of_flight     VARCHAR,
            source_country     VARCHAR,
            source_file        VARCHAR,
            load_ts            TIMESTAMP
        )
    """)
    return con


def by_name(results):
    return {r["name"]: r for r in results}


def test_clean_data_passes_all_checks():
    con = make_db()
    con.execute("""
        INSERT INTO staging.members VALUES
        ('AUS','1','Mike','PLT',NULL,DATE '1990-01-01',
         DATE '2022-01-01',DATE '2022-02-01',NULL,NULL,NULL)
    """)
    con.execute("""
        INSERT INTO raw.aus_members VALUES
        ('1','Mike','PLT','1990-01-01','2022-01-01','2022-02-01','AUS','AUS.csv',NULL)
    """)
    assert all(r["passed"] for r in run_checks(con))


def test_missing_mandatory_field_is_caught():
    con = make_db()
    con.execute("""
        INSERT INTO staging.members VALUES
        ('AUS','1',NULL,'PLT',NULL,NULL,NULL,NULL,NULL,NULL,NULL)
    """)
    assert by_name(run_checks(con))["mandatory_fields_present"]["passed"] is False


def test_duplicate_source_key_is_caught():
    con = make_db()
    con.execute("""
        INSERT INTO staging.members VALUES
        ('AUS','1','Mike','PLT',NULL,NULL,NULL,NULL,NULL,NULL,NULL),
        ('AUS','1','Mike','GLD',NULL,NULL,NULL,NULL,NULL,NULL,NULL)
    """)
    assert by_name(run_checks(con))["unique_source_key"]["passed"] is False


def test_invalid_tier_code_is_caught():
    con = make_db()
    con.execute("""
        INSERT INTO staging.members VALUES
        ('AUS','1','Mike','DIAMOND',NULL,NULL,NULL,NULL,NULL,NULL,NULL)
    """)
    assert by_name(run_checks(con))["valid_tier_code"]["passed"] is False


def test_flight_before_enrollment_is_caught():
    con = make_db()
    con.execute("""
        INSERT INTO staging.members VALUES
        ('AUS','1','Mike','PLT',NULL,NULL,
         DATE '2022-05-01',DATE '2022-01-01',NULL,NULL,NULL)
    """)
    assert by_name(run_checks(con))["flight_on_or_after_enrollment"]["passed"] is False


def test_unparseable_enrollment_date_is_caught():
    con = make_db()
    # staging enrollment is NULL (the bad date failed to parse)...
    con.execute("""
        INSERT INTO staging.members VALUES
        ('AUS','2','Jonnathan','GLD',NULL,NULL,
         NULL,DATE '2022-01-05',NULL,NULL,NULL)
    """)
    # ...but the raw file clearly had a value for it
    con.execute("""
        INSERT INTO raw.aus_members VALUES
        ('2','Jonnathan','GLD','1997-12-13','2021-13-13','2022-01-05','AUS','AUS.csv',NULL)
    """)
    assert by_name(run_checks(con))["aus_enrollment_date_parseable"]["passed"] is False