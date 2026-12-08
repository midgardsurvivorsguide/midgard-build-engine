-- Public Builds (Midgard Survivors Guide). Apply: npx wrangler@4 d1 execute msg-public --remote --file=schema.sql
CREATE TABLE IF NOT EXISTS builds (
  id        TEXT PRIMARY KEY,          -- 8 chars, same alphabet as short links
  hash      TEXT UNIQUE NOT NULL,      -- sha256 of the build payload (same build = same entry)
  payload   TEXT NOT NULL,             -- "z1." + the planner's #z payload
  cls       TEXT NOT NULL,
  name      TEXT NOT NULL,
  author    TEXT NOT NULL,
  goal      TEXT NOT NULL,             -- hell15 | emperium | mvp | farm | other
  descr     TEXT NOT NULL DEFAULT '',
  verified  INTEGER NOT NULL DEFAULT 0,-- 1 = the game's own export code was checked on the official relay
  game_code TEXT,
  run       TEXT,                      -- JSON summary of the game run (danger, oath, time, level, route, victory, version)
  oath      INTEGER NOT NULL DEFAULT 0,-- Hell 15 Oath level 0-40 (added 2026-11-25 with ALTER TABLE)
  edit_hash TEXT NOT NULL,             -- sha256 of the author's edit key
  ip_hash   TEXT NOT NULL,
  reports   INTEGER NOT NULL DEFAULT 0,
  hidden    INTEGER NOT NULL DEFAULT 0,-- 1 = hidden after 5 reports (admin queue)
  created   INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS builds_list ON builds (hidden, verified, created);
CREATE INDEX IF NOT EXISTS builds_cls ON builds (hidden, cls, created);
CREATE TABLE IF NOT EXISTS reports (
  build_id TEXT NOT NULL,
  ip_hash  TEXT NOT NULL,
  reason   TEXT,
  created  INTEGER NOT NULL,
  PRIMARY KEY (build_id, ip_hash)
);
CREATE TABLE IF NOT EXISTS bans (
  ip_hash TEXT PRIMARY KEY,
  created INTEGER NOT NULL
);
