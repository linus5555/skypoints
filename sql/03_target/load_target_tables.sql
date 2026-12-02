-- Split the resolved members into per-country target tables.
-- Assumes staging.resolved_members already exists.

DELETE FROM target.aus_members;
DELETE FROM target.usa_members;
DELETE FROM target.ind_members;

INSERT INTO target.aus_members SELECT * FROM staging.resolved_members WHERE source_country = 'AUS';
INSERT INTO target.usa_members SELECT * FROM staging.resolved_members WHERE source_country = 'USA';
INSERT INTO target.ind_members SELECT * FROM staging.resolved_members WHERE source_country = 'IND';