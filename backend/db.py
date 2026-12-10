import os
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = Path(os.environ.get('TASTE_DB', ROOT / 'data/taste.sqlite3'))
IMAGE_ROOT = Path(os.environ.get('TASTE_IMAGES', ROOT / 'data/images')).resolve()


def connect(path=None):
    path = Path(path or DB_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys = ON')
    version = db.execute('PRAGMA user_version').fetchone()[0]
    if version > 1:
        db.close()
        raise RuntimeError('Database schema is newer than this application')
    if version == 0:
        db.executescript('''
        CREATE TABLE items (id TEXT PRIMARY KEY, image_path TEXT NOT NULL, metadata TEXT NOT NULL);
        CREATE TABLE profiles (id TEXT PRIMARY KEY);
        INSERT INTO profiles VALUES ('local');
        CREATE TABLE ratings (
          profile_id TEXT REFERENCES profiles(id), item_id TEXT REFERENCES items(id),
          liked INTEGER NOT NULL CHECK(liked IN (0,1)),
          created_at TEXT NOT NULL, updated_at TEXT NOT NULL, revision TEXT NOT NULL,
          PRIMARY KEY(profile_id,item_id));
        CREATE TABLE operations (
          id TEXT PRIMARY KEY, profile_id TEXT NOT NULL, item_id TEXT NOT NULL,
          liked INTEGER NOT NULL, before_state TEXT, after_revision TEXT NOT NULL,
          undone INTEGER NOT NULL DEFAULT 0);
        PRAGMA user_version = 1;
        ''')
    return db
