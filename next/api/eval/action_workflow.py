"""Exercise Apply and Track in a fresh, temporary local PostgreSQL database."""

from contextlib import contextmanager
from datetime import timedelta
from unittest.mock import patch
from urllib.parse import urlsplit
from uuid import uuid4

import psycopg
from fastapi import HTTPException
from psycopg import sql

from app import actions, database
from app.analytics import library_analytics
from app.briefing import daily_briefing
from app.recommendations import attach_outcomes


@contextmanager
def temporary_library():
    original = database.DATABASE_URL
    url = urlsplit(original)
    if (url.scheme not in ("postgres", "postgresql") or url.hostname not in ("localhost", "127.0.0.1", "::1")
            or url.query or url.fragment):
        raise SystemExit("This evaluation requires a local PostgreSQL URL without overrides.")
    name = "mindvault_action_eval_" + uuid4().hex
    with psycopg.connect(original, autocommit=True) as admin:
        admin.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(name)))
        try:
            with patch.object(database, "DATABASE_URL", url._replace(path="/" + name).geturl()):
                database.initialize_database()
                yield
        finally:
            # Only the database created by this invocation is eligible for cleanup.
            admin.execute(sql.SQL("DROP DATABASE {}").format(sql.Identifier(name)))


def seed():
    a, b, goal = uuid4(), uuid4(), uuid4()
    with database.connect() as db:
        db.execute("INSERT INTO goals (id,name,kind) VALUES (%s,'Garden','project')", (goal,))
        for key, title, text in (
            (a, "Herb cuttings", "Root basil cuttings in clean water before planting."),
            (b, "Growing basil", "Measure the roots of basil cuttings after seven days."),
        ):
            db.execute("""
                INSERT INTO screenshots(id, title, original_name, stored_name, sha256, byte_size, media_type, extracted_text)
                VALUES (%s,%s,%s,%s,%s,100,'image/png',%s)
            """, (key, title, title + ".png", str(key), str(key), text))
    return a, b, goal


def rejects(code, call):
    try:
        call()
    except HTTPException as error:
        assert error.status_code == code
    else:
        raise AssertionError("Expected invalid request to be rejected")


def run():
    with temporary_library():
        a, b, goal = seed()
        today = actions.today()
        request = actions.CreateAction(kind="experiment", title="Measure basil growth", origin="answer",
                                       source_ids=[b, a], citations=[2, 4], goal_id=goal, review_on=today,
                                       question="How do I start?", answer="Measure after seven days [2]. Use water [4].")
        key = actions.create_action(request)["id"]
        rejects(409, lambda: actions.create_action(request))
        rejects(409, lambda: actions.create_action(request.model_copy(update={"source_ids": [b, uuid4()]})))
        rejects(409, lambda: actions.create_action(request.model_copy(update={"goal_id": uuid4()})))
        database.initialize_database()
        [item] = actions.list_actions()["items"]
        assert [source["citation"] for source in item["sources"]] == [2, 4]
        assert item["answer"] == request.answer and item["goal_id"] == goal and item["due"]
        assert daily_briefing()["reviews"][0]["id"] == key
        print("PASS ordered citations, missing sources, restart, duplicate submit and scheduled briefing")

        def state(version, change, **kwargs):
            return actions.change_action(key, actions.ChangeState(version=version, action=change, **kwargs))

        def signals(scope):
            rows = [{"id": str(a)}, {"id": str(b)}]
            with database.connect() as db:
                attach_outcomes(db, rows, scope)
            return [r["outcome_signal"] for r in rows]

        assert state(1, "remind_later")["review_on"] == today + timedelta(days=7)
        assert daily_briefing()["reviews"] == []
        rejects(409, lambda: state(1, "cancel"))
        state(2, "cancel")
        rejects(409, lambda: state(3, "outcome", outcome="worked"))
        state(3, "reopen")
        actions.edit_action(key, actions.EditAction(version=4, title="Count roots", kind="experiment",
                                                    goal_id=goal, review_on=today))
        state(5, "done")
        assert daily_briefing()["reviews"][0]["status"] == "pending_review"
        state(6, "outcome", outcome="worked", result="Several roots appeared.", learn=True)
        assert not daily_briefing()["reviews"]
        assert signals(goal) == ["worked"] * 2 and signals(None) == [None] * 2
        assert signals(uuid4()) == [None] * 2
        state(7, "outcome", outcome="didnt_work", learn=True)
        assert signals(goal) == ["didnt_work"] * 2
        state(8, "outcome", outcome="partial", learn=True)
        assert signals(goal) == [None] * 2
        state(9, "outcome", outcome="worked", learn=False)
        assert signals(goal) == [None] * 2
        print("PASS stale edits, cancel, reopen, edit, postpone, review, outcome corrections and learning scopes")

        for kind in ("decision", "draft", "task"):
            another = actions.create_action(actions.CreateAction(kind=kind, title="Try again", source_ids=[a]))
            actions.change_action(another["id"], actions.ChangeState(version=1, action="outcome",
                                                                    outcome="partial", result="Private result"))
        impact = library_analytics()["impact"]
        assert impact["totals"]["done"] == impact["totals"]["reviewed"] == 4
        assert impact["totals"]["worked"] == 1 and impact["totals"]["partial"] == 3
        assert impact["totals"]["sources_used"] == 2 and impact["categories"][0]["created"] == 4
        assert len(impact["goals"]) == 2 and "Private result" not in str(impact)
        assert library_analytics()["summary"]["applied"] == 0
        print("PASS four action types, repeated uses, unique sources, category counts and privacy")

        with database.connect() as db:
            db.execute("DELETE FROM screenshots WHERE id=%s", (b,))
        retained = next(item for item in actions.list_actions()["items"] if item["id"] == key)
        assert not retained["answer"] and not retained["question"] and len(retained["sources"]) == 1
        assert retained["outcome"] == "worked"
        rejects(409, lambda: actions.delete_action(key, 10))
        actions.delete_action(key, retained["version"])
        assert len(actions.list_actions()["items"]) == 3
        assert library_analytics()["impact"]["totals"]["worked"] == 0
        with database.connect() as db:
            assert db.execute("SELECT COUNT(*) AS n FROM screenshots").fetchone()["n"] == 1
        print("PASS source deletion, forgotten answer, preserved result and independent action deletion")


if __name__ == "__main__":
    run()
