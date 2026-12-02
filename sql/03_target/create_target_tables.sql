-- ============================================================
-- Target layer
-- One table per country, holding each member's resolved record
-- after the latest-record-wins rule. A member who moved countries
-- appears only in the country of their most recent flight.
-- All three tables share the same shape.
-- ============================================================

CREATE SCHEMA IF NOT EXISTS target;

CREATE TABLE IF NOT EXISTS target.aus_members (
    source_country     VARCHAR,
    source_member_id   VARCHAR,
    member_name        VARCHAR,
    tier_code          VARCHAR,
    account_type       VARCHAR,
    date_of_birth      DATE,
    enrollment_date    DATE,
    flight_date        DATE,
    age                INTEGER,
    stale_member       BOOLEAN,
    load_ts            TIMESTAMP
);

CREATE TABLE IF NOT EXISTS target.usa_members (
    source_country     VARCHAR,
    source_member_id   VARCHAR,
    member_name        VARCHAR,
    tier_code          VARCHAR,
    account_type       VARCHAR,
    date_of_birth      DATE,
    enrollment_date    DATE,
    flight_date        DATE,
    age                INTEGER,
    stale_member       BOOLEAN,
    load_ts            TIMESTAMP
);

CREATE TABLE IF NOT EXISTS target.ind_members (
    source_country     VARCHAR,
    source_member_id   VARCHAR,
    member_name        VARCHAR,
    tier_code          VARCHAR,
    account_type       VARCHAR,
    date_of_birth      DATE,
    enrollment_date    DATE,
    flight_date        DATE,
    age                INTEGER,
    stale_member       BOOLEAN,
    load_ts            TIMESTAMP
);