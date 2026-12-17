"""Disposable synthetic copies only."""
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile

if __package__:
    from . import editorial_backup as backup
else:
    import editorial_backup as backup


class EditorialBackupTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        self.project = root / "project"
        self.archive = root / "copy.zip"
        self.output = root / "restored"
        self.drafts = self.project / backup.DRAFTS
        self.files = backup.FILES | {backup.IMAGES + "/cover.png", backup.DRAFTS + "/.history.jsonl",
                                     backup.DRAFTS + "/scripts/clip.md", backup.DRAFTS + "/draft.md"}
        for name in self.files | {"personal.png", "mindvault/portfolio/private.json"}:
            path = self.project / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(name.encode())
        (self.project / "mindvault/.git").mkdir()

    def test_cli_roundtrip_exact_allowlist_and_modes(self):
        for args in [("create", self.project, self.archive), ("verify", self.archive),
                     ("restore", self.archive, self.output)]:
            result = subprocess.run([sys.executable, "-B", backup.__file__, *args], check=True,
                                    text=True, capture_output=True)
            self.assertIn(f"{len(self.files)} files", result.stdout)
        self.assertEqual(stat.S_IMODE(self.archive.stat().st_mode), 0o600)
        restored = {p.relative_to(self.output).as_posix() for p in self.output.rglob("*") if p.is_file()}
        self.assertEqual(restored, self.files)
        for name in self.files:
            path = self.output / name
            self.assertEqual(path.read_bytes(), name.encode())
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
            self.assertEqual(stat.S_IMODE(path.parent.stat().st_mode), 0o700)

    def test_require_history_and_reject_symlinks(self):
        (self.drafts / ".history.jsonl").unlink()
        with self.assertRaises(ValueError):
            backup.create(self.project, self.archive)
        (self.drafts / ".history.jsonl").symlink_to(self.project / "personal.png")
        with self.assertRaises(ValueError):
            backup.create(self.project, self.archive)
        self.assertFalse(self.archive.exists())

    def test_no_overwrite_and_no_checkout_destinations(self):
        with self.assertRaises(ValueError):
            backup.create(self.project, self.project / "mindvault/copy.zip")
        backup.create(self.project, self.archive)
        with self.assertRaises(FileExistsError):
            backup.create(self.project, self.archive)
        self.output.mkdir()
        with self.assertRaises(FileExistsError):
            backup.verify(self.archive, self.output)
        self.assertEqual(list(self.output.iterdir()), [])
        link = self.project / "alias"
        link.symlink_to(self.output)
        with self.assertRaises(ValueError):
            backup.verify(self.archive, link / "unexpected")

    def test_tamper_traversal_links_and_duplicates_rejected_before_restore(self):
        backup.create(self.project, self.archive)
        tampered = self.project / "second.zip"
        link = zipfile.ZipInfo(backup.DRAFTS + "/redirect")
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        for extra in [None, backup.DRAFTS + "/../public.txt", backup.DRAFTS + "/DRAFT.md",
                      "/absolute/path", "not-allowed", link]:
            with self.subTest(extra=extra):
                with zipfile.ZipFile(self.archive) as source, zipfile.ZipFile(tampered, "w") as z:
                    for name in source.namelist():
                        changed = extra is None and name.endswith("draft.md")
                        z.writestr(name, b"changed" if changed else source.read(name))
                    if extra:
                        z.writestr(extra, "invalid")
                with self.assertRaises(ValueError):
                    backup.verify(tampered, self.output)
                self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
