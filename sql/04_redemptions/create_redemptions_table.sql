-- ============================================================
-- Redemptions: a flattened, queryable form of the JSON feed.
-- One row per redeemed item. member_country + member_id are the
-- keys that join back to staging.members.
-- ============================================================

CREATE TABLE IF NOT EXISTS staging.redemptions (
    redemption_id     VARCHAR,
    member_country    VARCHAR,     -- joins to source_country
    member_id         VARCHAR,     -- joins to source_member_id
    redemption_date   DATE,
    channel           VARCHAR,
    reward_code       VARCHAR,
    reward_name       VARCHAR,
    points            INTEGER
);