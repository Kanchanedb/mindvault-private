"""Exercise the private writer in disposable, local Git repositories."""
import datetime as dt
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

if __package__:
    from . import draft_queue as queue
else:
    import draft_queue as queue


class PrivateQueueTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        root = patch.object(queue, "ROOT", self.root)
        root.start()
        self.addCleanup(root.stop)
        self.folder = self.root / queue.FOLDER
        self.folder.parent.mkdir()
        self.source = self.root / "README.md"
        self.source.write_text("Initial experiment")
        self.ignore = self.root / ".gitignore"
        self.ignore.write_text("/" + queue.FOLDER + "/\n")
        self.git("init", "-q")
        self.git("add", ".gitignore", "README.md")
        self.commit()

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=Local Test", "-c", "user.email=test@example.invalid",
                        "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null", *args],
                       cwd=self.root, check=True, capture_output=True)

    def commit(self):
        self.git("commit", "-qm", "Fixture")

    def entry(self, topic="test-skill", post="A useful result."):
        value = {name: "Verified local work" for name in queue.FIELDS}
        value.update(topic=topic, sources=["README.md"])
        if post is not None:
            value["post"] = post
        return value

    def scan(self, weekly=False):
        return queue.scan(queue.history(queue.queue_path()), weekly)

    def save(self, *entries, weekly=False):
        return queue.save(self.scan(weekly)["snapshot"], list(entries) or [self.entry()], weekly)

    def test_quiet_scan_and_private_output(self):
        first = self.scan()
        self.assertFalse(self.folder.exists())
        self.assertEqual(first["status"], "review")
        self.save()
        for name in ("portfolio/submissions/draft.json", ".env", "next/web/src/style.css"):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("Excluded")
        self.assertEqual(self.scan()["status"], "skip")
        self.assertEqual(self.save()["status"], "skip")
        self.assertEqual(self.folder.stat().st_mode & 0o777, 0o700)
        for path in self.folder.iterdir():
            self.git("check-ignore", "-q", str(path.relative_to(self.root)))
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(len(queue.history(self.folder)), 1)
        self.assertEqual(queue.git("ls-files", "--", queue.FOLDER), "")

    def test_uncommitted_work_and_ledger_only(self):
        self.save()
        self.source.write_text("A new decision")
        self.assertEqual(self.scan()["local"], ["README.md"])
        info = self.save(self.entry("research", None))
        self.assertEqual(info["drafts"], [])
        self.assertIn("Ledger only", (self.folder / "LEDGER.md").read_text())
        self.git("add", "README.md")
        self.commit()
        self.assertEqual(self.scan()["status"], "skip")
        new = self.root / "next/api/tests/test_result.py"
        new.parent.mkdir(parents=True)
        new.write_text("assert True")
        self.assertEqual(self.scan()["changed"], ["next/api/tests/test_result.py"])

    def test_owner_edits_and_duplicate_protection(self):
        draft = Path(self.save()["drafts"][0])
        draft.write_text("My own revised draft!")
        ledger = self.folder / "LEDGER.md"
        ledger.write_text(ledger.read_text() + "\nOwner notes\n")
        original = ledger.read_bytes()
        self.source.write_text("Revision")
        for candidate in [self.entry(post="Changed"), self.entry("another", "A USEFUL result"),
                          self.entry("edited", "my own\nrevised draft")]:
            with self.assertRaises(ValueError):
                self.save(candidate)
        self.assertEqual(ledger.read_bytes(), original)
        self.save(self.entry("new-skill", "A different observation."))
        self.assertTrue(ledger.read_bytes().startswith(original))
        self.assertEqual(draft.read_text(), "My own revised draft!")

    def test_reject_stale_or_unrelated_evidence(self):
        token = self.scan()["snapshot"]
        self.source.write_text("Different evidence")
        with self.assertRaisesRegex(ValueError, "Evidence changed"):
            queue.save(token, [self.entry()])
        self.save()
        self.ignore.write_text("/" + queue.FOLDER + "/\n*.bak\n")
        (self.root / "decisions.md").write_text("New")
        with self.assertRaisesRegex(ValueError, "changed file"):
            self.save(self.entry("new", "New post."))
        self.assertEqual(len(queue.history(self.folder)), 1)

    def test_weekly_is_distinct_once_and_respects_edits(self):
        self.save()
        self.source.write_text("Useful changes")
        self.save(self.entry("report", "Second lesson."))
        self.assertEqual(self.scan()["status"], "skip")
        self.assertEqual(self.scan(True)["status"], "review")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.save(self.entry("repeat", "Second lesson."), weekly=True)
        self.save(self.entry("week", "A new cross-cutting lesson."), weekly=True)
        self.source.write_text("Another decision")
        self.assertEqual(self.scan(True)["status"], "skip")
        self.assertEqual(self.scan()["status"], "review")

    def test_no_unchanged_weekly_reissue(self):
        self.source.write_text("Changed since initial commit")
        self.save(weekly=True)
        next_week = queue.today() + dt.timedelta(days=7)
        with patch.object(queue, "today", return_value=next_week):
            self.assertEqual(self.scan(True)["status"], "skip")

    def test_fail_closed_on_unsafe_queue(self):
        self.ignore.write_text("")
        with self.assertRaisesRegex(ValueError, "gitignore"):
            self.scan()
        self.ignore.write_text("/" + queue.FOLDER + "/\n")
        self.save()
        journal = self.folder / ".history.jsonl"
        original = journal.read_text()
        journal.write_text("")
        with self.assertRaisesRegex(ValueError, "history"):
            self.scan()
        journal.write_text(original)
        (self.folder / "alias").symlink_to(self.source)
        with self.assertRaisesRegex(ValueError, "symlinks"):
            self.scan()

    def test_no_partial_batch_on_invalid_input(self):
        with self.assertRaises(ValueError):
            self.save(self.entry(), self.entry("another", "A useful result."))
        self.assertFalse((self.folder / "LEDGER.md").exists())
        self.assertFalse(list(self.folder.glob("*.md")))
        self.save()
        self.source.write_text("A new day")
        with self.assertRaisesRegex(ValueError, "one new post"):
            self.save(self.entry("one", "One"), self.entry("two", "Two"))
        self.assertEqual(len(json.loads((self.folder / ".history.jsonl").read_text())["entries"]), 1)


if __name__ == "__main__":
    unittest.main()
