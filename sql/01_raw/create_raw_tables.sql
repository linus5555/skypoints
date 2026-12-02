-- ============================================================
-- Raw / landing layer
-- One table per source. Every data column is VARCHAR so that
-- dirty values (bad dates, integer dates, blanks) load without
-- failing. Cleaning and typing happen later, in staging.
-- ============================================================

CREATE SCHEMA IF NOT EXISTS raw;

-- Australia (source: AUS.csv)
CREATE TABLE IF NOT EXISTS raw.aus_members (
    unique_id           VARCHAR,
    member_name         VARCHAR,
    tier_type           VARCHAR,
    date_of_birth       VARCHAR,
    date_of_enrollment  VARCHAR,
    date_of_flight      VARCHAR,
    -- audit columns
    source_country      VARCHAR,
    source_file         VARCHAR,
    load_ts             TIMESTAMP
);

-- USA (source: USA.xlsx) -- note: no birth-date column in the source
CREATE TABLE IF NOT EXISTS raw.usa_members (
    id                  VARCHAR,
    name                VARCHAR,
    tier_code           VARCHAR,
    enrollment_date     VARCHAR,
    flight_date         VARCHAR,
    -- audit columns
    source_country      VARCHAR,
    source_file         VARCHAR,
    load_ts             TIMESTAMP
);

-- India (source: IND.xlsx) -- note: has an extra individual_or_corporate column
CREATE TABLE IF NOT EXISTS raw.ind_members (
    id                      VARCHAR,
    name                    VARCHAR,
    dob                     VARCHAR,
    tier_code               VARCHAR,
    enrollment_date         VARCHAR,
    individual_or_corporate VARCHAR,
    flight_date             VARCHAR,
    -- audit columns
    source_country          VARCHAR,
    source_file             VARCHAR,
    load_ts                 TIMESTAMP
);