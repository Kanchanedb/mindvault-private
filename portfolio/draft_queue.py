"""Local evidence scan and append-only draft queue. No network or publishing."""
import argparse
import datetime as dt
import fcntl
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
FOLDER = "portfolio/linkedin-drafts"
DOCS = ("product-evolution.md", "decisions.md", "README.md", "saturday-plan.md",
        "next/README.md", "next/architecture.md", "next/retrieval.md")
CODE = re.compile(r"(?:next/api/(?:app|tests|eval)/\w+\.py|next/web/src/[\w-]+\.(?:js|jsx)"
                  r"|next/scripts/[\w-]+\.sh|app/(?:server\.py|ocr\.swift))")
PATHS = (*DOCS, "next/api/app", "next/api/tests", "next/api/eval", "next/web/src",
         "next/scripts", "app/server.py", "app/ocr.swift")
FIELDS = ("topic", "milestone", "skill", "problem", "decision", "why", "tradeoff",
          "evidence", "gap", "angle")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip("\n")


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def post_key(body):
    return digest(" ".join(re.findall(r"\w+", body.casefold())))


def today():
    return dt.datetime.now(ZoneInfo("America/New_York")).date()


def allowed(name):
    return name in DOCS or bool(CODE.fullmatch(name))


def queue_path():
    folder = ROOT / FOLDER
    if folder.resolve() != folder or git("ls-files", "--", FOLDER):
        raise ValueError("Queue must be local, untracked and free of symlinks.")
    if subprocess.run(["git", "check-ignore", "-q", FOLDER + "/LEDGER.md"], cwd=ROOT).returncode:
        raise ValueError("Restore the private queue rule in .gitignore first.")
    if folder.exists():
        if folder.stat().st_mode & 0o077 or any(p.is_symlink() for p in folder.iterdir()):
            raise ValueError("Keep the queue owner-only and free of symlinks.")
    return folder


def history(folder):
    path = folder / ".history.jsonl"
    if not path.exists():
        if (folder / "LEDGER.md").exists():
            raise ValueError("Restore the private history before continuing.")
        return []
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    if not rows and (folder / "LEDGER.md").exists():
        raise ValueError("Restore the private history before continuing.")
    if rows and not (folder / "LEDGER.md").is_file():
        raise ValueError("Restore the private ledger before continuing.")
    return rows


def snapshot():
    # Use working contents, so committing an already reviewed edit adds no story.
    names = git("ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", *PATHS)
    paths = [name for name in names.split("\0") if allowed(name)]
    for name in paths:
        path = ROOT / name
        if path.resolve() != path:
            raise ValueError("Review source symlinks before scanning.")
    paths = sorted(name for name in paths if (ROOT / name).is_file())
    hashes = git("hash-object", "--no-filters", "--", *paths).splitlines() if paths else []
    return dict(zip(paths, hashes, strict=True))


def scan(rows, weekly=False):
    files = snapshot()
    head = git("rev-parse", "HEAD")
    day = today()
    week = day.strftime("%G-W%V")
    scope = week if weekly else "daily"
    previous = next((row for row in reversed(rows) if row["scope"] == "daily"), None)
    base = previous["head"] if previous else None
    before = previous["files"] if previous else {}
    if weekly:
        # Include daily work even if it has already been recorded in the ledger.
        monday = day - dt.timedelta(days=day.weekday())
        since = dt.datetime.combine(monday, dt.time(), ZoneInfo("America/New_York"))
        base = git("rev-list", "-1", "--first-parent", "--before=@" + str(int(since.timestamp()) - 1), head)
        before = {}
        if base:
            for line in git("ls-tree", "-r", base, "--", *PATHS).splitlines():
                info, name = line.split("\t", 1)
                if allowed(name):
                    before[name] = info.split()[2]
    changed = sorted(k for k in files.keys() | before.keys() if files.get(k) != before.get(k))
    signature = digest(json.dumps([scope, files], sort_keys=True))
    seen = any(row["snapshot"] == signature or (weekly and
               (row["scope"] == week or (row["scope"] != "daily" and row["files"] == files)))
               for row in rows)
    dirty = set(git("diff", "--no-renames", "--name-only", head, "--", *PATHS).splitlines())
    dirty.update(git("ls-files", "--others", "--exclude-standard", "--", *PATHS).splitlines())
    return dict(status="skip" if seen or not changed else "review", snapshot=signature,
                scope=scope, day=str(day), head=head, base=base, changed=changed,
                local=sorted(x for x in dirty if allowed(x)), files=files,
                previous=[entry for row in rows for entry in row["entries"]])


def prepare(folder, info, entries):
    if not isinstance(entries, list) or not entries:
        raise ValueError("Supply a nonempty JSON array of decisions.")
    topics = {item["topic"] for item in info["previous"]}
    written = {item["digest"] for item in info["previous"] if item["draft"]}
    written.update(post_key(p.read_text()) for p in folder.glob("????-??-??-*.md"))
    notes, drafts, records = [], {}, []
    for entry in entries:
        if not isinstance(entry, dict) or entry.keys() - set(FIELDS) - {"sources", "post"}:
            raise ValueError("Unexpected field in entry.")
        for field in FIELDS:
            value = entry.get(field)
            if not isinstance(value, str) or not value.strip() or "\n" in value:
                raise ValueError("Expected one nonempty line for " + field)
        topic, sources = entry["topic"], entry.get("sources")
        if not re.fullmatch("[a-z0-9]+(?:-[a-z0-9]+)*", topic) or len(topic) > 85 or topic in topics:
            raise ValueError("Invalid or previously recorded topic: " + topic)
        topics.add(topic)
        if (not isinstance(sources, list) or not sources or any(s not in info["files"] for s in sources)
                or not set(sources).intersection(info["changed"])):
            raise ValueError("Cite relevant existing sources including one changed file for " + topic)
        links = " · ".join(f"[{s}](../../{s})" + (" (local edits)" if s in info["local"] else "")
                           for s in sources)
        name = None
        state = "Ledger only"
        body = entry.get("post", "")
        if not isinstance(body, str) or ("post" in entry and not body.strip()) or len(body) > 3000:
            raise ValueError("Supply a complete post or omit the post field.")
        if body:
            if post_key(body) in written:
                raise ValueError("Duplicate post. Check the recorded topics and owner edits.")
            written.add(post_key(body))
            name = f"{info['day']}-{topic}.md"
            if (folder / name).exists():
                raise ValueError("Draft already exists. Keep the original.")
            drafts[name] = body.strip() + "\n"
            state = f"[Ready for review]({name})"
        records.append(dict(topic=topic, draft=name, digest=post_key(body) if body else None))
        notes.append(
            f"### {entry['milestone']} · {entry['skill']}\n\n"
            f"**Problem** {entry['problem']}\n\n"
            f"**Decision** {entry['decision']} {entry['why']}\n\n"
            f"**Trade-off** {entry['tradeoff']}\n\n"
            f"**Evidence** {entry['evidence']}\n\n{links}\n\n"
            f"**Next check** {entry['gap']}\n\n"
            f"**LinkedIn angle** {entry['angle']}\n\n**Draft** {state} · " + chr(96) + topic + chr(96))
    return records, drafts, "\n\n".join(notes)


def save(token, entries, weekly=False):
    folder = queue_path()
    folder.mkdir(exist_ok=True, mode=0o700)
    path = folder / ".history.jsonl"
    if not path.exists() and (folder / "LEDGER.md").exists():
        raise ValueError("Missing history. Keep the existing ledger intact.")
    with path.open("a+") as journal:
        os.fchmod(journal.fileno(), 0o600)
        fcntl.flock(journal, fcntl.LOCK_EX)
        rows = history(folder)
        info = scan(rows, weekly)
        if token != info["snapshot"]:
            raise ValueError("Evidence changed. Scan and verify again.")
        if info["status"] != "review":
            return {"status": "skip", "reason": "No new evidence or already recorded."}
        records, drafts, notes = prepare(folder, info, entries)
        if len(drafts) > 1 and (rows or weekly):
            raise ValueError("Select one new post for this review. Other entries can be ledger only.")
        ledger = folder / "LEDGER.md"
        header = "\n\n" if rows else "# MindVault builder ledger\n\nPrivate working notes. Evidence links open local project files. Dates below mark the review. The milestone numbers follow the product history.\n\n"
        title = f"## {info['day']} · " + ("Weekly review" if weekly else "Build review")
        header += title + f"\n\nLocal base " + info["head"][:10] + ". Files marked local edits include uncommitted work.\n\n"
        for name, text in drafts.items():
            with (folder / name).open("x") as stream:
                os.fchmod(stream.fileno(), 0o600)
                stream.write(text)
        with ledger.open("a" if rows else "x") as stream:
            os.fchmod(stream.fileno(), 0o600)
            stream.write(header + notes + "\n")
        journal.write(json.dumps({k: info[k] for k in ("day", "head", "scope", "snapshot", "files")}
                                 | {"entries": records}) + "\n")
        journal.flush()
    return {"status": "saved", "ledger": str(ledger), "entries": len(records),
            "drafts": [str(folder / name) for name in drafts]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["scan", "save"])
    parser.add_argument("--weekly", action="store_true")
    parser.add_argument("--snapshot")
    args = parser.parse_args()
    if args.command == "scan":
        result = scan(history(queue_path()), args.weekly)
        result.pop("files")
        for row in result["previous"]:
            row.pop("digest")
    elif not args.snapshot:
        parser.error("Use --snapshot from the matching scan.")
    else:
        result = save(args.snapshot, json.load(sys.stdin), args.weekly)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
