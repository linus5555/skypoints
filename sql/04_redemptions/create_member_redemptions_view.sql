-- A convenience view joining each redemption item to its member profile.
-- Redemptions reference members by (member_country, member_id), mapping to
-- (source_country, source_member_id) in staging.members.
-- LEFT JOIN so unmatched redemptions (orphans) remain visible.
CREATE OR REPLACE VIEW staging.member_redemptions AS
SELECT
    r.redemption_id,
    r.redemption_date,
    r.channel,
    r.reward_code,
    r.reward_name,
    r.points,
    m.source_country   AS member_country,
    m.source_member_id AS member_id,
    m.member_name,
    m.tier_code
FROM staging.redemptions r
LEFT JOIN staging.members m
    ON m.source_country   = r.member_country
   AND m.source_member_id = r.member_id;