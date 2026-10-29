import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path


class Store:
    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.executescript("""
                CREATE TABLE IF NOT EXISTS nodes (
                  node_id TEXT PRIMARY KEY, label TEXT NOT NULL, kind TEXT NOT NULL,
                  profile_id TEXT NOT NULL, parent_node_id TEXT REFERENCES nodes(node_id),
                  token_hash TEXT NOT NULL, moisture_low REAL, moisture_high REAL,
                  stale_after_minutes INTEGER NOT NULL DEFAULT 30, created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS readings (
                  id INTEGER PRIMARY KEY, node_id TEXT NOT NULL REFERENCES nodes(node_id),
                  boot_id TEXT NOT NULL, sequence INTEGER NOT NULL, received_at TEXT NOT NULL,
                  payload TEXT NOT NULL, UNIQUE(node_id, boot_id, sequence)
                );
                CREATE INDEX IF NOT EXISTS readings_node_id ON readings(node_id, id DESC);
                CREATE TABLE IF NOT EXISTS labs (
                  id INTEGER PRIMARY KEY, node_id TEXT NOT NULL REFERENCES nodes(node_id),
                  received_at TEXT NOT NULL, payload TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS traps (
                  node_id TEXT PRIMARY KEY REFERENCES nodes(node_id), image BLOB NOT NULL,
                  received_at TEXT NOT NULL, calibration TEXT, result TEXT NOT NULL
                );
                PRAGMA user_version=1;
            """)
            columns = {row[1] for row in db.execute("PRAGMA table_info(nodes)")}
            if "trap_review_pct" not in columns:
                db.execute("ALTER TABLE nodes ADD COLUMN trap_review_pct REAL NOT NULL DEFAULT 15")

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        try:
            with db:
                yield db
        finally:
            db.close()

    def node(self, node_id):
        with self.connect() as db:
            row = db.execute("SELECT * FROM nodes WHERE node_id=?", (node_id,)).fetchone()
            return dict(row) if row else None

    def backup(self, destination: Path):
        with self.connect() as db, sqlite3.connect(destination) as target:
            db.backup(target)


def unpack_reading(row):
    return {**json.loads(row["payload"]), "received_at": row["received_at"]}
