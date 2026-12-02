-- The winning record for each member, by latest flight (latest-record-wins).
CREATE OR REPLACE VIEW staging.resolved_members AS
WITH ranked AS (
    SELECT
        source_country, source_member_id, member_name, tier_code, account_type,
        date_of_birth, enrollment_date, flight_date, age, stale_member, load_ts,
        ROW_NUMBER() OVER (
            PARTITION BY UPPER(TRIM(member_name))
            ORDER BY flight_date DESC NULLS LAST,
                     enrollment_date DESC NULLS LAST,
                     source_country ASC
        ) AS rn
    FROM staging.members
)
SELECT
    source_country, source_member_id, member_name, tier_code, account_type,
    date_of_birth, enrollment_date, flight_date, age, stale_member, load_ts
FROM ranked
WHERE rn = 1;