-- Flatten the nested JSON feed into one row per redeemed item.
INSERT INTO staging.redemptions
    (redemption_id, member_country, member_id, redemption_date,
     channel, reward_code, reward_name, points)
WITH exploded AS (
    SELECT
        redemption_id,
        member,
        redemption_date,
        channel,
        UNNEST(items) AS item          -- one row per reward item
    FROM read_json_auto('{json_path}')
)
SELECT
    redemption_id,
    member.country            AS member_country,
    member.member_id          AS member_id,
    CAST(redemption_date AS DATE) AS redemption_date,
    channel,
    item.reward_code          AS reward_code,
    item.reward_name          AS reward_name,
    item.points               AS points
FROM exploded;