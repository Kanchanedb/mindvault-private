"""Read the repository's product decision record for the signed-in timeline."""

import re

from .config import PROJECT_ROOT

RECORD = PROJECT_ROOT / "product-evolution.md"


def plain(text):
    # Keep the link text. The downloadable Markdown retains its source links.
    return re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text).replace("**", "").strip()


def timeline(markdown):
    updated = re.search(r"^\*\*Last updated ([^.]+)\.\*\*", markdown, re.M)
    _, _, body = markdown.partition("## Milestones\n")
    history, _, future = body.partition("## Decisions still open")
    entries = []
    for block in re.split(r"^### ", history, flags=re.M)[1:]:
        heading, _, content = block.partition("\n")
        number, _, title = heading.partition(" · ")
        meta = content.strip().partition("\n")[0].strip("*").split(" · ")
        fields = {key.lower(): plain(value) for key, value in
                  re.findall(r"^\*\*(Trigger|Decision|Trade-off|Evidence)\*\* (.+)$", content, re.M)}
        if not number.isdigit() or len(meta) != 3 or len(fields) != 4:
            continue
        entries.append({"id": number, "title": title.strip(), "date": meta[0], "track": meta[1],
                        "status": meta[2], **fields})
    pending = [plain(line[2:]) for line in future.partition("\n## ")[0].splitlines()
               if line.startswith("- ")]
    return {"updated": updated.group(1) if updated else "", "entries": entries, "pending": pending}
