import duckdb
from skypoints.pipeline import run_pipeline


def test_pipeline_builds_expected_target_counts(tmp_path):
    db = tmp_path / "test.duckdb"
    run_pipeline(db_path=db, show_report=False)

    con = duckdb.connect(str(db))
    counts = {
        "aus": con.execute("SELECT COUNT(*) FROM target.aus_members").fetchone()[0],
        "usa": con.execute("SELECT COUNT(*) FROM target.usa_members").fetchone()[0],
        "ind": con.execute("SELECT COUNT(*) FROM target.ind_members").fetchone()[0],
    }
    con.close()
    assert counts == {"aus": 3, "usa": 2, "ind": 3}