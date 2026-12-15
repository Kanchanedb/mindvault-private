"""Test library-wide themes with real local embeddings and six invented screenshots.

Use the Docker and Ollama setup in eval/ask_quality.py, substituting
mindvault_theme_eval for the database name and running .venv/bin/python -m eval.theme_quality.
"""
import re
import sys

from .ask_quality import fixture_id, normalized, open_fixture, seed


GROUPS = {
    "orchard": {
        "orchard-branches.png": ("Winter orchard pruning. Remove dead branches from apple trees in the dormant season.", ""),
        "orchard-canopy.png": ("Orchard pruning for light. Thin crossing branches to let sunlight reach the apple canopy.", ""),
    },
    "violin": {
        "violin-bow.png": ("Violin bow practice. Draw a slow bow on each open string to keep the tone even.", ""),
        "violin-phrasing.png": ("Violin bow practice for phrasing. Change bow speed to shape the melody on sustained notes.", ""),
    },
    "espresso": {
        "espresso-grind.png": ("Espresso extraction. Adjust the coffee grind to slow the flow through the portafilter.", ""),
        "espresso-dose.png": ("Espresso extraction with a scale. Weigh the coffee dose and shot yield to compare several brews.", ""),
    },
}
DOCUMENTS = {filename: document for group in GROUPS.values() for filename, document in group.items()}
REPEAT_CAPTURE = {"orchard-branches-copy.png": (DOCUMENTS["orchard-branches.png"][0] + " 8:45", "")}
QUESTION = "What themes appear across my library?"


def traceable_themes(response):
    answer = response["answer"]
    cards = response["sources"]
    references = {int(n) for n in re.findall(r"\[(\d+)\]", answer)}
    if len(references) != len(cards) or references != {card["citation_number"] for card in cards}:
        return False
    # Three unrelated subjects with two independent originals each require more
    # than the ordinary five-screenshot Ask shortlist.
    if {card["original_name"] for card in cards} != set(DOCUMENTS):
        return False
    for card in cards:
        name = card["original_name"]
        if card["id"] != str(fixture_id(name)) or not card["excerpt"].strip():
            return False
        parts = [normalized(part) for part in re.split(r"…|\.\.\.", card["excerpt"]) if part.strip()]
        if not parts or any(part not in normalized(DOCUMENTS[name][0]) for part in parts):
            return False
    terms = {"orchard": ("orchard", "prun", "apple tree"), "violin": ("violin", "bow"),
             "espresso": ("espresso", "coffee")}
    filenames = {card["citation_number"]: card["original_name"] for card in cards}
    supported_groups = set()
    for paragraph in answer.casefold().split("\n\n"):
        citations = {filenames[int(n)] for n in re.findall(r"\[(\d+)\]", paragraph)}
        for group, originals in GROUPS.items():
            if citations == set(originals) and any(term in paragraph for term in terms[group]):
                supported_groups.add(group)
    return supported_groups == set(GROUPS)


def too_little_evidence(response):
    return not response["sources"] and bool(re.search(r"recurr|more|distinct|enough|at least two", response["answer"], re.I))


def run():
    owned = DOCUMENTS | REPEAT_CAPTURE
    db = open_fixture("mindvault_theme_eval", owned)
    from app import main

    def ask(question):
        response = main.ask_mindvault(main.AskQuestion(question=question))
        print(f"{question}\n{response['answer']}\nCards: {[s['original_name'] for s in response['sources']]}", flush=True)
        return response

    # On a repeat run, reset only the known fixture originals.
    with db.connect() as connection:
        connection.execute("DELETE FROM screenshots WHERE id = ANY(%s::uuid[])", ([fixture_id(n) for n in owned],))
    first = "orchard-branches.png"
    seed(db, {first: DOCUMENTS[first]})
    results = {"one screenshot cannot establish a recurring theme": too_little_evidence(ask(QUESTION))}
    seed(db, REPEAT_CAPTURE)
    results["a repeat capture cannot establish a recurring theme"] = too_little_evidence(ask(QUESTION))
    with db.connect() as connection:
        connection.execute("DELETE FROM screenshots WHERE id = %s", (fixture_id("orchard-branches-copy.png"),))
    seed(db, {name: document for name, document in DOCUMENTS.items() if name != first})
    for question in (QUESTION, "What topics keep coming up across my saved screenshots?"):
        results[question] = traceable_themes(ask(question))
    direct = ask("Which season is recommended for removing dead branches from apple trees?")
    results["a specific question still uses its individual source"] = (
        "dormant" in direct["answer"].casefold()
        and {s["original_name"] for s in direct["sources"]} == {"orchard-branches.png"}
    )
    for case, passed in results.items():
        print(f"{'PASS' if passed else 'FAIL'}  {case}")
    return all(results.values())


if __name__ == "__main__":
    sys.exit(0 if run() else 1)
