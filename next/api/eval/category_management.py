"""Run with MINDVAULT_EVAL_DATABASE_URL pointing to a disposable mindvault_category_eval."""

import os
import uuid
from urllib.parse import urlsplit

from fastapi import HTTPException


def run():
    url = os.environ.get("MINDVAULT_EVAL_DATABASE_URL", "")
    parts = urlsplit(url)
    if (parts.scheme not in ("postgres", "postgresql") or parts.hostname not in {"127.0.0.1", "localhost", "::1"}
            or parts.path != "/mindvault_category_eval" or parts.query):
        raise SystemExit("Use a dedicated local database named mindvault_category_eval.")
    os.environ["DATABASE_URL"] = url
    from app import database
    from app.category_management import CategoryAction, manage, overview, undo_merge
    from app.category_enrichment import examples_for
    from app.category_matching import category_report
    from app import category_discovery
    from app.category_matching import auto_assign_new

    database.initialize_database()
    database.initialize_database()
    with database.connect() as db, db.transaction(force_rollback=True):
        def create(name):
            return db.execute("INSERT INTO categories(name,auto_assign_since) VALUES (%s,now()) RETURNING id",
                              (name,)).fetchone()["id"]

        def item(name, review="confirmed"):
            key = uuid.uuid4()
            db.execute("""
                INSERT INTO screenshots (id, original_name, stored_name, media_type, byte_size, sha256,
                    extracted_text, category, review_status)
                VALUES (%s,%s,%s,'image/png',40,%s,'Grafting tips and plant care',%s,%s)
            """, (key, str(key), str(key), str(key), name, review))
            return key

        def check_error(call):
            try:
                call()
            except HTTPException as exc:
                assert exc.status_code in (404, 409, 422)
                return
            raise AssertionError("Expected an invalid request to fail")

        def change(action, name="Orchard", **values):
            return manage(db, a, CategoryAction(action=action, expected_name=name, **values))

        a, b = create("Fruit trees"), create("Plants")
        first, second, third = item("Fruit trees"), item("Fruit trees", "suggested"), item("Plants")
        db.execute("""
            INSERT INTO category_feedback(screenshot_id,category,decision,previous_category)
            VALUES (%s,'Fruit trees','accepted','Unsorted'),(%s,'Plants','rejected','Unsorted'),
                   (%s,'Plants','accepted','Fruit trees')
        """, (first, first, third))
        check_error(lambda: change("rename", "Fruit trees", new_name="pLAnTs"))
        check_error(lambda: change("rename", "Fruit trees", new_name="Unsorted"))
        change("rename", "Fruit trees", new_name="Orchard")
        check_error(lambda: change("archive", "Fruit trees"))
        assert db.execute("SELECT aliases FROM categories WHERE id=%s", (a,)).fetchone()["aliases"] == ["Fruit trees"]
        assert db.execute("SELECT previous_category FROM category_feedback WHERE screenshot_id=%s",
                          (third,)).fetchone()["previous_category"] == "Orchard"
        assert len(examples_for(db, "Orchard")) == 1
        change("archive")
        assert "Orchard" not in [p["name"] for p in category_report(db)["profiles"]]
        assert not any(m["id"] == str(second) for m in category_report(db)["matches"])
        row = next(p for p in overview(db)["items"] if p["id"] == str(a))
        assert row["archived"] and row["filed"] == 2 and row["confirmed"] == 1 and not row["auto_assign"]
        check_error(lambda: change("merge", target_id=b))
        change("restore")
        check_error(lambda: change("preview_merge", target_id=a))
        preview = change("preview_merge", target_id=b)
        assert (preview["moving"], preview["confirmed"], preview["conflicts"], preview["filed_after"]) == (2,1,1,3)
        check_error(lambda: change("merge", target_id=b))
        db.execute("UPDATE screenshots SET review_status='category_confirmed' WHERE id=%s", (second,))
        check_error(lambda: change("merge", target_id=b, preview=preview["preview"]))
        def merge_once():
            key = change("preview_merge", target_id=b)["preview"]
            change("merge", target_id=b, preview=key)
            return overview(db)["undo"]["id"]
        merge_id = merge_once()
        assert len(examples_for(db, "Plants")) == 3
        assert db.execute("SELECT count(*) AS n FROM category_feedback WHERE screenshot_id=%s",
                          (first,)).fetchone()["n"] == 1
        assert db.execute("SELECT decision FROM category_feedback WHERE screenshot_id=%s",
                          (first,)).fetchone()["decision"] == "accepted"
        undo_merge(db, merge_id)
        assert len(examples_for(db, "Orchard")) == 2
        assert len(examples_for(db, "Plants")) == 1
        assert db.execute("SELECT count(*) AS n FROM category_feedback WHERE screenshot_id=%s",
                          (first,)).fetchone()["n"] == 2
        check_error(lambda: undo_merge(db, merge_id))
        second_merge = merge_once()
        item("Plants")
        check_error(lambda: undo_merge(db, second_merge))
        print("PASS category identity, counts, examples, archive, restore, preview, merge conflicts, undo and stale edits")

    with database.connect() as db, db.transaction(force_rollback=True):
        def insert(text, category="Unsorted", review="needs_review"):
            key = uuid.uuid4()
            db.execute("""
                INSERT INTO screenshots (id,original_name,stored_name,media_type,byte_size,sha256,
                  extracted_text,category,review_status) VALUES (%s,%s,%s,'image/png',22,%s,%s,%s,%s)
            """, (key, str(key), str(key), str(key), text, category, review))
            return key

        db.execute("""INSERT INTO categories(name,keywords,auto_assign_since)
            VALUES ('Kitchen garden',ARRAY['cuttings','basil','pruning'],now())""")
        for n in range(5):
            insert(f"Pruning and basil cuttings {n}", "Kitchen garden", "confirmed")
            insert(f"Completely unrelated material {n}", "Unsorted", "confirmed")
        # A correction only changes the threshold when it improves the replay.
        wrong = insert("Illustration of basil cuttings")
        test = insert("Basil cuttings illustration")

        def policy(asset=None):
            return next(c["confidence_policy"] for c in category_report(db, asset)["profiles"]
                        if c["name"] == "Kitchen garden")

        assert policy()["level"] == "standard"
        db.execute("""INSERT INTO category_feedback(screenshot_id,category,decision)
                      VALUES (%s,'Kitchen garden','rejected')""", (wrong,))
        assert policy() == policy(test) and policy()["level"] == "careful"
        assert auto_assign_new(db, test) == "Unsorted"
        db.execute("DELETE FROM category_feedback WHERE screenshot_id=%s", (wrong,))
        assert policy()["level"] == "standard"
        assert auto_assign_new(db, test) == "Kitchen garden"
        assert policy()["positive"] == 5  # The provisional assignment cannot teach itself.
        # A lone vector would match itself perfectly if replay leaked its own label.
        vector_id = insert("Text without keywords", "Kitchen garden", "confirmed")
        db.execute("UPDATE screenshots SET embedding=array_fill(1.0,ARRAY[768])::vector WHERE id=%s", (vector_id,))
        from app.category_matching import load_evidence
        assert "positive" not in load_evidence(db, vector_id)[str(vector_id)]["Kitchen garden"]
        print("PASS adaptive thresholds, correction, retraction, single-upload parity and self-exclusion")

    with database.connect() as db, db.transaction(force_rollback=True):
        ids = [insert("Coral reef diving " + noun) for noun in ("fish", "currents", "turtle")]
        def idea():
            return next(row for row in category_discovery.discover(db)["items"] if "coral" in row["name"].lower()
                        or any("coral" in value for value in row["keywords"]))
        key = idea()["id"]
        category_discovery.change_visibility(db, key, False)
        assert idea()["hidden"]
        check_error(lambda: category_discovery.verify_discovery(db, key))
        ids.append(insert("Coral reef diving ocean"))
        assert idea()["hidden"]
        check_error(lambda: category_discovery.change_visibility(db, key, True))
        category_discovery.change_visibility(db, idea()["id"], True)
        current = idea()["id"]
        members = category_discovery.verify_discovery(db, current)
        category_discovery.remember(db, current, members, create("Marine life"))
        assert not any(x["id"] == current for x in category_discovery.discover(db)["items"])
        assert all(row["category"] == "Unsorted" for row in db.execute("SELECT category FROM screenshots"))
        db.execute("DELETE FROM screenshots WHERE id=%s", (ids[0],))
        assert not db.execute("SELECT 1 FROM category_discovery_members WHERE screenshot_id=%s", (ids[0],)).fetchone()
        print("PASS discovery, hidden decisions across new uploads, stale drafts, approval and deletion")


if __name__ == "__main__":
    run()
