CREATE TABLE IF NOT EXISTS storage_format (
    singleton INTEGER PRIMARY KEY CHECK (singleton = 1),
    passwords TEXT NOT NULL,
    notes TEXT NOT NULL,
    dataset_id TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    owner_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    content TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS notes_by_owner ON notes(owner_id, id);
