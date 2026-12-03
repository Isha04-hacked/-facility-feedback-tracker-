"""Database and report rules for the facility feedback system."""
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from uuid import uuid4

LOCATIONS = ('Classroom', 'Washroom', 'Library', 'Hallway', 'Cafeteria', 'Other')
CATEGORIES = ('Cleaning', 'Plumbing', 'Electrical', 'Furniture', 'Safety', 'Other')
NEXT_STATUS = {'New': 'In Progress', 'In Progress': 'Resolved'}


class ReportStore:
    def __init__(self, path):
        self.path = path
        with closing(self.connect()) as db, db:
            db.execute('''CREATE TABLE IF NOT EXISTS reports (
                id TEXT PRIMARY KEY, location TEXT NOT NULL,
                category TEXT NOT NULL, description TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('New','In Progress','Resolved')),
                created_at TEXT NOT NULL, updated_at TEXT NOT NULL)''')

    def connect(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        return db

    def create(self, location, category, description):
        description = description.strip()
        if location not in LOCATIONS or category not in CATEGORIES or not 5 <= len(description) <= 500:
            raise ValueError('Choose a location and category, and enter 5–500 characters.')
        report_id = 'FAC-' + uuid4().hex[:16].upper()
        now = datetime.now(timezone.utc).isoformat(timespec='seconds')
        with closing(self.connect()) as db, db:
            db.execute('INSERT INTO reports VALUES (?,?,?,?,?,?,?)',
                       (report_id, location, category, description, 'New', now, now))
        return report_id

    def get(self, report_id):
        with closing(self.connect()) as db:
            row = db.execute('SELECT * FROM reports WHERE id=?', (report_id.strip().upper(),)).fetchone()
            return dict(row) if row else None

    def all(self):
        with closing(self.connect()) as db:
            return [dict(row) for row in db.execute('SELECT * FROM reports ORDER BY created_at DESC, rowid DESC')]

    def advance(self, report_id, expected):
        next_status = NEXT_STATUS.get(expected)
        if not next_status:
            return False
        with closing(self.connect()) as db, db:
            result = db.execute('UPDATE reports SET status=?, updated_at=? WHERE id=? AND status=?',
                (next_status, datetime.now(timezone.utc).isoformat(timespec='seconds'), report_id, expected))
            return result.rowcount == 1
