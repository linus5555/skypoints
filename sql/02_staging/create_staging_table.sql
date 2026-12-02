-- ============================================================
-- Staging layer
-- One unified, cleaned table for all three countries.
-- Dates are real DATE types; missing/invalid dates become NULL.
-- Age and Stale_Member are created here, populated in step 2.4.
-- ============================================================

CREATE SCHEMA IF NOT EXISTS staging;

CREATE TABLE IF NOT EXISTS staging.members (
    -- identity and origin
    source_country      VARCHAR,     -- AUS / USA / IND
    source_member_id    VARCHAR,     -- original id within the source file
    member_name         VARCHAR,

    -- attributes
    tier_code           VARCHAR,     -- PLT / GLD / SLV
    account_type        VARCHAR,     -- Individual / Corporate (India only; NULL elsewhere)

    -- cleaned dates (real DATE type now)
    date_of_birth       DATE,        -- NULL when missing (all USA, AUS Mike)
    enrollment_date     DATE,        -- NULL when unparseable (e.g. 2021-13-13)
    flight_date         DATE,

    -- derived columns (populated in step 2.4)
    age                 INTEGER,     -- from date_of_birth; NULL if DOB missing
    stale_member        BOOLEAN,     -- TRUE if days since flight_date > 90

    -- lineage
    source_file         VARCHAR,
    load_ts             TIMESTAMP
);