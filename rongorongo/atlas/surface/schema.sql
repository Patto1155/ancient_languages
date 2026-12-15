PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS surfaces(
 surface_id TEXT PRIMARY KEY, item TEXT NOT NULL, side TEXT, media_type TEXT NOT NULL,
 is_retouched INTEGER CHECK(is_retouched IN (0,1)), license TEXT NOT NULL,
 sha256 TEXT NOT NULL CHECK(length(sha256)=64), source_url TEXT NOT NULL,
 width INTEGER NOT NULL, height INTEGER NOT NULL, note TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS regions(
 region_id TEXT PRIMARY KEY, surface_id TEXT NOT NULL REFERENCES surfaces,
 bbox_px TEXT NOT NULL, ceipp_anchor TEXT, registration TEXT NOT NULL,
 rotation INTEGER NOT NULL CHECK(rotation IN (0,180)));
CREATE TABLE IF NOT EXISTS blind_tracings(
 tracing_id TEXT PRIMARY KEY, region_id TEXT NOT NULL REFERENCES regions,
 method TEXT NOT NULL, author TEXT NOT NULL, groove_mask BLOB NOT NULL,
 uncertain_mask BLOB NOT NULL, damage_mask BLOB NOT NULL,
 created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS readings(
 reading_id TEXT PRIMARY KEY, region_id TEXT NOT NULL REFERENCES regions,
 proposed_code TEXT NOT NULL, author TEXT NOT NULL, blinded INTEGER NOT NULL CHECK(blinded IN (0,1)));
CREATE VIEW IF NOT EXISTS review_candidates AS
 SELECT * FROM regions JOIN surfaces USING(surface_id)
 WHERE is_retouched=0 AND media_type IN ('photo','raking_photo','3d_mesh')
 AND registration='verified';
