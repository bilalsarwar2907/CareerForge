import sqlite3
from datetime import datetime
from careerforge.config import DB_PATH


class ApplicationRepository:
    """All SQLite access for the job application tracker."""

    def __init__(self, db_path=None):
        self.db_path = db_path

    def _connect(self):
        """Open the DB and make sure the table (with an owner column) exists."""
        conn = sqlite3.connect(self.db_path or DB_PATH)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company TEXT, role TEXT, status TEXT, created_at TEXT,
                owner TEXT
            )
        """)
        # Older databases were made without the owner column: add it once.
        columns = [row[1] for row in conn.execute("PRAGMA table_info(applications)")]
        if "owner" not in columns:
            conn.execute("ALTER TABLE applications ADD COLUMN owner TEXT")
            conn.commit()
        return conn

    def save(self, company: str, role: str, status: str, owner: str | None = None) -> dict:
        """Save one application (owned by owner, if given) and return the new total."""
        conn = self._connect()
        conn.execute(
            "INSERT INTO applications (company, role, status, created_at, owner) VALUES (?, ?, ?, ?, ?)",
            (company, role, status, datetime.now().isoformat(), owner)
        )
        conn.commit()
        if owner is None:
            count = conn.execute("SELECT COUNT(*) FROM applications").fetchone()[0]
        else:
            count = conn.execute(
                "SELECT COUNT(*) FROM applications WHERE owner = ?", (owner,)
            ).fetchone()[0]
        conn.close()
        return {"saved": True, "total_applications": count}

    def list_all(self, owner: str | None = None) -> list:
        """List applications, newest first. With an owner: only that owner's rows."""
        conn = self._connect()
        if owner is None:
            rows = conn.execute(
                "SELECT company, role, status, created_at FROM applications ORDER BY created_at DESC"
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT company, role, status, created_at FROM applications "
                "WHERE owner = ? ORDER BY created_at DESC",
                (owner,)
            ).fetchall()
        conn.close()
        return [{"company": r[0], "role": r[1], "status": r[2], "date": r[3]} for r in rows]


_default = ApplicationRepository()


def save_application(company: str, role: str, status: str, owner: str | None = None) -> dict:
    """Save application to SQLite."""
    return _default.save(company, role, status, owner)


def list_applications(owner: str | None = None) -> list:
    """List tracked applications from SQLite (only one owner's, if given)."""
    return _default.list_all(owner)