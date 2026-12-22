CREATE TABLE IF NOT EXISTS requests(
 id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL,
 twin TEXT NOT NULL,
 created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS recent_requests ON requests(created_at DESC);
CREATE INDEX IF NOT EXISTS same_requests ON requests(twin, created_at);
