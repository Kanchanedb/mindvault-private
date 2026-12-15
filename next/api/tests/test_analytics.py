"""Run the analytics aggregates on isolated, in-memory data."""

import json
import sqlite3
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from app.analytics import library_analytics


class FixtureConnection(sqlite3.Connection):
    """Adapt PostgreSQL parameter markers and UTC datetimes to SQLite."""

    def execute(self, sql, parameters=()):
        params = [p.isoformat() if isinstance(p, datetime) else p for p in parameters]
        return super().execute(sql.replace("%s", "?"), params)


class LibraryAnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:", factory=FixtureConnection)
        self.addCleanup(self.db.close)
        self.db.row_factory = lambda cursor, row: dict(zip((c[0] for c in cursor.description), row))
        self.db.executescript("""
            CREATE TABLE screenshots (
                id TEXT PRIMARY KEY, category TEXT, imported_at TEXT, extracted_text TEXT,
                embedding TEXT, review_status TEXT, why_saved TEXT, goal_id TEXT
            );
            CREATE TABLE goals (id TEXT PRIMARY KEY, name TEXT, kind TEXT, intent TEXT);
            CREATE TABLE screenshot_activity (
                screenshot_id TEXT PRIMARY KEY, open_count INTEGER, applied_at TEXT,
                first_shown_at TEXT, rating TEXT, snoozed_until TEXT
            );
            CREATE TABLE goal_recommendations (
                screenshot_id TEXT, goal_id TEXT, applied_at TEXT,
                first_shown_at TEXT, rating TEXT, snoozed_until TEXT
            );
        """)
        self.enterContext(patch("app.analytics.connect", return_value=self.db))
        self.recent = datetime.now(timezone.utc) - timedelta(days=1)
        self.old = self.recent - timedelta(days=10)

    def test_empty_library_has_both_feedback_scopes_and_no_sample(self):
        result = library_analytics()
        self.assertEqual(set(result["summary"].values()), {0})
        self.assertEqual(result["categories"], [])
        self.assertEqual(result["goals"], [])
        self.assertEqual(set(result["feedback"]), {"goals", "briefing"})
        for counts in result["feedback"].values():
            self.assertEqual(set(counts.values()), {0})

    def test_coverage_and_exact_link_counts_include_empty_projects(self):
        self.db.executescript("""
            INSERT INTO goals VALUES ('g', 'Garden', 'goal', 'private goal focus'),
                                     ('p', 'Work', 'project', ' ');
        """)
        self.db.execute("""
            INSERT INTO screenshots VALUES
                ('a', 'Food', %s, 'private OCR', 'private vector', 'confirmed', 'private note', 'g'),
                ('b', 'Food', %s, 'text', NULL, 'suggested', '', NULL),
                ('c', 'Unsorted', %s, '', NULL, 'needs_review', '  ', NULL)
        """, (self.recent, self.old, self.old))

        result = library_analytics()
        self.assertEqual(result["summary"], {
            "total": 3, "added_last_7_days": 1, "with_text": 2, "indexed": 1, "reviewed": 1,
            "without_notes": 2, "unlinked": 2, "opened": 0, "applied": 0,
        })
        self.assertEqual(result["categories"], [{"name": "Food", "count": 2}, {"name": "Unsorted", "count": 1}])
        self.assertEqual(result["goals"], [
            {"id": "g", "name": "Garden", "kind": "goal", "has_focus": True, "count": 1},
            {"id": "p", "name": "Work", "kind": "project", "has_focus": False, "count": 0},
        ])
        self.assertNotIn("private", json.dumps(result))

    def test_feedback_does_not_multiply_screenshots_or_count_unseen_votes_as_shown(self):
        self.db.executescript("""
            INSERT INTO screenshots (id, category) VALUES ('a', 'Food'), ('b', 'Food'), ('c', 'Food');
            INSERT INTO goals VALUES ('g', 'Garden', 'goal', ''), ('p', 'Work', 'project', '');
        """)
        self.db.execute("""
            INSERT INTO goal_recommendations VALUES
                ('a', 'g', %s, %s, 'useful', NULL),
                ('a', 'p', %s, %s, NULL, NULL),
                ('b', 'g', %s, NULL, 'useful', %s),
                ('c', 'g', NULL, %s, 'off_topic', %s)
        """, (self.old, self.old, self.old, self.old, self.old,
              self.recent + timedelta(days=3), self.old, self.old))
        self.db.execute("""
            INSERT INTO screenshot_activity VALUES
                ('a', 8, %s, %s, 'off_topic', NULL),
                ('b', 0, NULL, NULL, NULL, NULL)
        """, (self.recent, self.old))

        data = library_analytics()
        self.assertEqual(data["summary"]["total"], 3)
        self.assertEqual(data["summary"]["applied"], 2)
        self.assertEqual(data["summary"]["opened"], 1)
        self.assertEqual(data["feedback"]["goals"], {
            "shown": 3, "rated_shown": 2, "useful_shown": 1, "useful": 2, "off_topic": 1, "snoozed": 1,
        })
        self.assertEqual(data["feedback"]["briefing"], {
            "shown": 1, "rated_shown": 1, "useful_shown": 0, "useful": 0, "off_topic": 1, "snoozed": 0,
        })
