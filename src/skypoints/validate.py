"""Data-quality checks for the SkyPoints pipeline.

Each check is a SQL query that returns the offending rows. A check passes
when it returns zero rows. run_checks runs them all; print_report summarizes.
"""

CHECKS = [
    {
        "name": "mandatory_fields_present",
        "severity": "ERROR",
        "description": "source_member_id, member_name and tier_code must be present",
        "sql": """
            SELECT source_country, source_member_id, member_name, tier_code
            FROM staging.members
            WHERE source_member_id IS NULL OR TRIM(source_member_id) = ''
               OR member_name IS NULL OR TRIM(member_name) = ''
               OR tier_code IS NULL OR TRIM(tier_code) = ''
        """,
    },
    {
        "name": "unique_source_key",
        "severity": "ERROR",
        "description": "(source_country, source_member_id) must be unique",
        "sql": """
            SELECT source_country, source_member_id, COUNT(*) AS occurrences
            FROM staging.members
            GROUP BY source_country, source_member_id
            HAVING COUNT(*) > 1
        """,
    },
    {
        "name": "valid_tier_code",
        "severity": "ERROR",
        "description": "tier_code must be one of PLT, GLD, SLV",
        "sql": """
            SELECT source_country, source_member_id, tier_code
            FROM staging.members
            WHERE tier_code NOT IN ('PLT', 'GLD', 'SLV')
        """,
    },
    {
        "name": "dob_not_in_future",
        "severity": "WARNING",
        "description": "date_of_birth must not be in the future",
        "sql": """
            SELECT source_country, source_member_id, date_of_birth
            FROM staging.members
            WHERE date_of_birth IS NOT NULL AND date_of_birth > CURRENT_DATE
        """,
    },
    {
        "name": "flight_on_or_after_enrollment",
        "severity": "WARNING",
        "description": "flight_date should not be earlier than enrollment_date",
        "sql": """
            SELECT source_country, source_member_id, enrollment_date, flight_date
            FROM staging.members
            WHERE enrollment_date IS NOT NULL AND flight_date IS NOT NULL
              AND flight_date < enrollment_date
        """,
    },
    {
        "name": "aus_enrollment_date_parseable",
        "severity": "WARNING",
        "description": "AUS enrollment dates present in raw must parse (catches bad dates like 2021-13-13)",
        "sql": """
            SELECT s.source_country, s.source_member_id, r.date_of_enrollment AS raw_value
            FROM raw.aus_members r
            JOIN staging.members s
              ON s.source_country = 'AUS' AND s.source_member_id = r.unique_id
            WHERE r.date_of_enrollment IS NOT NULL
              AND TRIM(r.date_of_enrollment) <> ''
              AND UPPER(TRIM(r.date_of_enrollment)) <> 'NULL'
              AND s.enrollment_date IS NULL
        """,
    },
]


def run_checks(con):
    """Run every check against the connection. Returns a list of result dicts."""
    results = []
    for check in CHECKS:
        rows = con.cursor().execute(check["sql"]).fetchall()
        results.append({
            "name": check["name"],
            "severity": check["severity"],
            "description": check["description"],
            "violations": len(rows),
            "passed": len(rows) == 0,
            "rows": rows,
        })
    return results


def print_report(results):
    """Pretty-print the validation results."""
    print(f"{'CHECK':<34} {'SEVERITY':<9} {'RESULT':<6} VIOLATIONS")
    print("-" * 70)
    for r in results:
        status = "PASS" if r["passed"] else "FAIL"
        print(f"{r['name']:<34} {r['severity']:<9} {status:<6} {r['violations']}")
    failed = [r for r in results if not r["passed"]]
    print("-" * 70)
    print(f"{len(results) - len(failed)} passed, {len(failed)} with violations")