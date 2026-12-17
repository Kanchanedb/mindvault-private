"""Back up local editorial files. Use a private or encrypted volume for off-device copies.

    python3 -B portfolio/editorial_backup.py create PROJECT NEW_ARCHIVE.zip
    python3 -B portfolio/editorial_backup.py verify ARCHIVE.zip
    python3 -B portfolio/editorial_backup.py restore ARCHIVE.zip NEW_DIRECTORY

PROJECT contains mindvault/ and the two articles. Outputs must be new, outside Git
checkouts, under existing directories. The manifest detects corruption. It does
not authenticate the author of an archive. Restore only your own backups.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import unicodedata
import zipfile

PREFIX = "MindVault-LinkedIn-"
FILES = {PREFIX + name + ext for name in ("article", "evolution")
         for ext in (".md", ".html", ".docx")} | {PREFIX + "series.zip"}
IMAGES = PREFIX + "images"
DRAFTS = "mindvault/portfolio/linkedin-drafts"
MANIFEST = "SHA256.json"


def check_name(name):
    parts = name.split("/")
    if (not (name in FILES or name.startswith((IMAGES + "/", DRAFTS + "/")))
            or any(s.casefold() in ("", ".", "..", ".git") for s in parts)
            or any(c in "\\:" or ord(c) < 32 for c in name)):
        raise ValueError(f"Unexpected path {name!r}")


def require_complete(names):
    missing = (FILES | {DRAFTS + "/.history.jsonl"}) - set(names)
    if missing or not any(name.startswith(IMAGES + "/") for name in names):
        raise ValueError("Incomplete articles, images or draft history")


def check_path(path, *, output=False):
    if ".." in path.parts:
        raise ValueError("Use a canonical path without parent traversal")
    for parent in (path, *path.parents):
        if parent.is_symlink():
            raise ValueError(f"Unexpected symlink {parent}")
        if output and os.path.lexists(parent / ".git"):
            raise ValueError("Choose a destination outside Git checkouts")
    if output and path.exists():
        raise FileExistsError(path)


def source_files(project):
    def walk(path):
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink {path}")
        if path.is_dir():
            for child in sorted(path.iterdir()):
                yield from walk(child)
        elif path.is_file():
            yield path
        else:
            raise ValueError(f"Missing or special file {path}")

    for name in sorted(FILES | {IMAGES, DRAFTS}):
        path = project / name
        check_path(path)
        for source in walk(path):
            relative = source.relative_to(project).as_posix()
            check_name(relative)
            yield relative, source


def transfer(reader, writer=None):
    digest = hashlib.sha256()
    while block := reader.read(1024 * 1024):
        digest.update(block)
        if writer is not None:
            writer.write(block)
    return digest.hexdigest()


def new_file(path):
    return open(path, "xb", opener=lambda file, flags: os.open(file, flags, 0o600))


def create(project, archive):
    check_path(archive, output=True)
    if any(project / folder in archive.parents for folder in (IMAGES, DRAFTS)):
        raise ValueError("Choose a destination outside the source folders")
    files = dict(source_files(project))
    require_complete(files)
    manifest = {}
    with new_file(archive) as target:
        try:
            with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=1) as z:
                for name, path in files.items():
                    with path.open("rb") as reader, z.open(name, "w") as writer:
                        manifest[name] = transfer(reader, writer)
                z.writestr(MANIFEST, json.dumps(manifest, sort_keys=True))
            target.flush()
            return verify(archive)
        except BaseException:
            archive.unlink()
            raise


def verify(archive, destination=None):
    check_path(archive)
    if not archive.is_file():
        raise ValueError("Expected a regular archive file")
    with zipfile.ZipFile(archive) as z:
        entries = z.infolist()
        names = {unicodedata.normalize("NFD", item.filename.casefold()) for item in entries}
        if len(names) != len(entries) or MANIFEST not in z.namelist():
            raise ValueError("Duplicate entry or missing manifest")
        for item in entries:
            if item.orig_filename != item.filename or stat.S_IFMT(item.external_attr >> 16) not in (0, stat.S_IFREG):
                raise ValueError("Unexpected member type")
            if item.filename != MANIFEST:
                check_name(item.filename)
        require_complete(z.namelist())
        actual = {}
        total = 0
        for item in entries:
            if item.filename != MANIFEST:
                with z.open(item) as reader:
                    actual[item.filename] = transfer(reader)
                total += item.file_size
        if actual != json.loads(z.read(MANIFEST)):
            raise ValueError("SHA-256 manifest mismatch")
        if destination is not None:
            check_path(destination, output=True)
            destination.mkdir(mode=0o700)
            try:
                for name, expected in actual.items():
                    path = destination / name
                    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
                    with z.open(name) as reader, new_file(path) as writer:
                        if transfer(reader, writer) != expected:
                            raise ValueError(f"Copy failed for {name!r}")
            except BaseException:
                shutil.rmtree(destination)
                raise
        return len(actual), total


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for command, fields in (("create", ("project", "archive")), ("verify", ("archive",)),
                            ("restore", ("archive", "destination"))):
        sub = commands.add_parser(command)
        for field in fields:
            sub.add_argument(field, type=lambda value: Path(value).expanduser().absolute())
    args = parser.parse_args()
    os.umask(0o077)
    try:
        if args.command == "create":
            count, total = create(args.project, args.archive)
        else:
            count, total = verify(args.archive, getattr(args, "destination", None))
    except (OSError, ValueError, zipfile.BadZipFile, RuntimeError) as exc:
        parser.error(str(exc))
    print(f"SHA-256 verified {count} files, {total} bytes")


if __name__ == "__main__":
    main()
