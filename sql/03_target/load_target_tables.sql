-- Resolve duplicates with latest-record-wins, then split members by country.

-- A view of the winning record for each member (recomputed from staging each run)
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

-- clear the target tables first, so re-running is safe (idempotent)
DELETE FROM target.aus_members;
DELETE FROM target.usa_members;
DELETE FROM target.ind_members;

-- route each winning member into their country's table
INSERT INTO target.aus_members SELECT * FROM staging.resolved_members WHERE source_country = 'AUS';
INSERT INTO target.usa_members SELECT * FROM staging.resolved_members WHERE source_country = 'USA';
INSERT INTO target.ind_members SELECT * FROM staging.resolved_members WHERE source_country = 'IND';