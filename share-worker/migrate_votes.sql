-- 2026-11-25: likes/dislikes on Public Builds, Community Feedback
ALTER TABLE builds ADD COLUMN likes INTEGER NOT NULL DEFAULT 0;
ALTER TABLE builds ADD COLUMN dislikes INTEGER NOT NULL DEFAULT 0;
CREATE TABLE IF NOT EXISTS feedback (
  id        TEXT PRIMARY KEY,
  cat       TEXT NOT NULL,             -- idea | bug | other
  author    TEXT NOT NULL,
  body      TEXT NOT NULL,
  likes     INTEGER NOT NULL DEFAULT 0,
  dislikes  INTEGER NOT NULL DEFAULT 0,
  reports   INTEGER NOT NULL DEFAULT 0,
  hidden    INTEGER NOT NULL DEFAULT 0,
  edit_hash TEXT NOT NULL,
  ip_hash   TEXT NOT NULL,
  created   INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS feedback_list ON feedback (hidden, created);
CREATE TABLE IF NOT EXISTS votes (     -- one vote per IP per item; kind b = build, f = feedback
  kind    TEXT NOT NULL,
  item_id TEXT NOT NULL,
  ip_hash TEXT NOT NULL,
  value   INTEGER NOT NULL,            -- 1 like, -1 dislike
  created INTEGER NOT NULL,
  PRIMARY KEY (kind, item_id, ip_hash)
);
