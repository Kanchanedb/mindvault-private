"""Exercise Ask with invented OCR, a disposable local PostgreSQL DB, and local Ollama.

With Ollama running, use a dedicated database from next/api:

  docker run --rm -d --name mindvault-ask-eval -p 127.0.0.1:55438:5432 \
    -e POSTGRES_DB=mindvault_ask_eval -e POSTGRES_PASSWORD=fixture-only pineconeteam/pg_pinecone:pg17
  export MINDVAULT_EVAL_DATABASE_URL=postgresql://postgres:fixture-only@127.0.0.1:55438/mindvault_ask_eval
  .venv/bin/python -m eval.ask_quality
  docker stop mindvault-ask-eval

Each answerable case checks both the direct answer and the excerpt on the expected
source card. A negative case expects evidence-insufficient wording and no citations.
"""
import os
import re
import sys
import uuid
from hashlib import sha256
from urllib.parse import urlsplit


RECIPE_FILE = "IMG_4170.png"
RECIPES = ("Moringa Dal", "Coconut Stir-Fry", "Moringa Chapati", "Moringa Leaf Soup")
PREFACE = (
    "Community notebook entry {i}. Volunteers gathered for the monthly planning session. "
    "They arranged the chairs and recorded the suggestions for the next meeting. "
    "The coordinator will bring the printed agenda and participants can write additional notes.\n"
)
DOCUMENTS = {
    RECIPE_FILE: (
        "".join(PREFACE.format(i=i) for i in range(1, 11))
        + "\n8:41  |  Garden cookbook\n…get the leaves ready before starting.\n"
        "Moringa Dal  Simmer yellow lentils with moringa leaves, turmeric and fresh lemon. "
        "One recipe uses a pressure cooker.\n"
        "Coconut Stir-Fry\nToss chopped moringa leaves with grated coconut and mustard seeds.\n"
        "Moringa Chapati: Fold chopped leaves into soft wheat dough\n"
        "before rolling. Cook each flatbread in a skillet.\n"
        "Moringa Leaf\nSoup  Blend tender moringa leaves with onions and ginger. "
        "For the soup, simmer the leaves for 12 minutes before blending.\n"
        "Share   Watch later   0:24 / 3:32",
        "I wanted ideas for using greens from the community garden.",
    ),
    "writing-prompts.png": (
        "Explain and understand. Rewrite a technical idea using simple words. Compare options "
        "by weighing risks, benefits and tradeoffs. Save useful prompts for future projects.", "",
    ),
    "team-emails.png": (
        "Five email templates worth saving. Use a meeting recap to record decisions, owners and "
        "deadlines. Ask teammates to flag anything that is missing.", "",
    ),
    "conference.png": (
        "Conference packing checklist. Bring your badge, a notebook and the printed schedule. "
        "Team registration opens at eight in the morning.", "",
    ),
    "IMG_2408.png": (
        "A recipe for better meetings. Pick one decision, invite its owner and keep the agenda short. "
        "Save the recipe for planning your next workshop. Reflect on the result with the facilitator.", "",
    ),
}
CASES = (
    ("recipe list after long preface", "What recipes did I save?", RECIPE_FILE, RECIPES),
    ("semantic paraphrase", "Which dishes can I make with green leafy vegetables?", RECIPE_FILE, RECIPES),
    ("specific detail", "How many minutes should I simmer the leaves for Moringa Leaf Soup?", RECIPE_FILE, ("12",)),
    ("missing detail in a relevant source", "How many calories per serving does the Moringa Leaf Soup contain?", None, ()),
    ("unrelated question", "What is my flight confirmation code for Lisbon?", None, ()),
    ("conference time", "When does registration for the conference start?", "conference.png", ("eight",)),
    ("owner's reason", "Why did I save the garden cookbook?", RECIPE_FILE, ("your note", "community garden")),
    ("time belongs to another dish", "How many minutes should I simmer Moringa Dal?", None, ()),
    ("lowercase dish has no recorded time", "how many minutes should i simmer moringa dal?", None, ()),
    ("conference checklist", "What items should I bring to the conference?", "conference.png", ("badge", "notebook", "printed schedule")),
    ("template lacks actual owner and due date", "Who owns the meeting recap and what deadline did they give?", None, ()),
    ("equivalent saved-recipes wording", "Which cooking recipes are in my screenshots?", RECIPE_FILE, RECIPES),
    ("equivalent ingredient wording", "What are the names of the dishes using moringa leaves?", RECIPE_FILE, RECIPES),
)


def normalized(text):
    return " " + " ".join(re.findall(r"\w+", text.casefold())) + " "


def open_fixture(database_name, documents):
    url = os.environ.get("MINDVAULT_EVAL_DATABASE_URL", "")
    database = urlsplit(url)
    if (database.scheme not in {"postgres", "postgresql"} or database.query or
            database.hostname not in {"localhost", "127.0.0.1", "::1"} or database.path != "/" + database_name):
        sys.exit(f"Set MINDVAULT_EVAL_DATABASE_URL to a dedicated local database named {database_name}.")
    os.environ["DATABASE_URL"] = url
    os.environ["OLLAMA_BASE_URL"] = "http://127.0.0.1:11434"
    os.environ.setdefault("OLLAMA_CHAT_MODEL", "llama3.2:3b")
    os.environ.setdefault("OLLAMA_EMBED_MODEL", "nomic-embed-text")
    import psycopg
    from app import database as db

    fixture_ids = [fixture_id(name) for name in documents]
    # The application's connection factory registers the pgvector type as it connects.
    with psycopg.connect(url) as connection:
        if connection.execute("SELECT to_regclass('public.screenshots')").fetchone()[0]:
            unknown = connection.execute(
                "SELECT EXISTS(SELECT 1 FROM screenshots WHERE NOT (id = ANY(%s::uuid[])))",
                (fixture_ids,),
            ).fetchone()[0]
            if unknown:
                sys.exit("The evaluation database contains other screenshots. Use an empty disposable database.")
        connection.execute("CREATE EXTENSION IF NOT EXISTS vector")
    db.initialize_database()
    return db


def fixture_id(filename):
    return uuid.uuid5(uuid.NAMESPACE_URL, "mindvault-eval/" + filename)


def seed(db, documents):
    from app import services
    from app.category_matching import UNSORTED
    for filename, (ocr, note) in documents.items():
        asset_id = fixture_id(filename)
        with db.connect() as connection:
            connection.execute("""
                INSERT INTO screenshots (id, original_name, stored_name, media_type, byte_size,
                                         sha256, extracted_text, why_saved, text_status, category)
                VALUES (%s, %s, %s, 'image/png', %s, %s, %s, %s, 'Text extracted', %s)
                ON CONFLICT (id) DO UPDATE SET extracted_text = EXCLUDED.extracted_text,
                    why_saved = EXCLUDED.why_saved, category = EXCLUDED.category,
                    byte_size = EXCLUDED.byte_size, sha256 = EXCLUDED.sha256
            """, (asset_id, filename, filename, len(ocr), sha256(ocr.encode()).hexdigest(), ocr,
                  note, UNSORTED))
        if services.save_embedding(str(asset_id), ocr, note) != "ready":
            sys.exit("Unable to embed the fixture with local Ollama.")


def run():
    db = open_fixture("mindvault_ask_eval", DOCUMENTS)
    from app import main
    seed(db, DOCUMENTS)
    passed = 0
    for name, question, expected_file, expected in CASES:
        response = main.ask_mindvault(main.AskQuestion(question=question))
        answer = response["answer"]
        sources = response["sources"]
        filenames = {item["original_name"] for item in sources}
        if expected_file:
            combined_excerpt = normalized(" ".join(s["excerpt"] for s in sources))
            normalized_answer = normalized(answer)
            unverified = re.search(r"couldn.t verify|couldn.t complete|matching passage you can check", answer, re.I)
            correct = not unverified and filenames == {expected_file} and all(
                normalized(term) in normalized_answer and normalized(term) in combined_excerpt for term in expected
            )
            if expected == RECIPES:
                # Every recipe bullet must name one of the actual dishes. A reply that
                # appends an unrelated "recipe" or OCR navigation label fails the case.
                bullets = re.findall(r"^\s*(?:[•*-]|\d+[.)])\s+(.+)", answer, flags=re.M)
                if bullets:
                    named = [[dish for dish in RECIPES if normalized(dish) in normalized(bullet)] for bullet in bullets]
                    correct = correct and len(named) == len(RECIPES) and all(len(dishes) == 1 for dishes in named)
        else:
            correct = not sources and bool(re.search(
                r"insufficient|enough|couldn.t|cannot|can.t|could not|unable|no (?:evidence|support|match)|"
                r"doesn.t|does not|did not|didn.t", answer, re.I
            ))
        passed += correct
        print(f"{'PASS' if correct else 'FAIL'}  {name}\n  {answer}\n  Sources: {sorted(filenames)}", flush=True)
    print(f"{passed}/{len(CASES)} cases passed.", flush=True)
    return passed == len(CASES)


if __name__ == "__main__":
    sys.exit(0 if run() else 1)
