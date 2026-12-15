"""Read-only, whole-library counts. No screenshot or note content leaves PostgreSQL."""

from datetime import datetime, timedelta, timezone

from .database import connect


def library_analytics():
    now = datetime.now(timezone.utc)
    with connect() as db:
        # A screenshot can be applied to several goals and the briefing. Count
        # it only once, without multiplying the other totals by its goal count.
        summary = db.execute("""
            SELECT count(*) AS total,
                   count(*) FILTER (WHERE s.imported_at BETWEEN %s AND %s) AS added_last_7_days,
                   count(*) FILTER (WHERE trim(s.extracted_text) <> '') AS with_text,
                   count(*) FILTER (WHERE s.embedding IS NOT NULL) AS indexed,
                   count(*) FILTER (WHERE s.review_status = 'confirmed') AS reviewed,
                   count(*) FILTER (WHERE trim(s.why_saved) = '') AS without_notes,
                   count(*) FILTER (WHERE s.goal_id IS NULL) AS unlinked,
                   count(*) FILTER (WHERE a.open_count > 0) AS opened,
                   count(*) FILTER (WHERE a.applied_at IS NOT NULL OR s.id IN (
                       SELECT screenshot_id FROM goal_recommendations WHERE applied_at IS NOT NULL
                   )) AS applied
            FROM screenshots s LEFT JOIN screenshot_activity a ON a.screenshot_id = s.id
        """, (now - timedelta(days=7), now)).fetchone()

        categories = db.execute("""
            SELECT category AS name, count(*) AS count
            FROM screenshots
            GROUP BY category ORDER BY count(*) DESC, lower(category), category
        """).fetchall()

        goals = db.execute("""
            SELECT CAST(g.id AS text) AS id, g.name, g.kind, trim(g.intent) <> '' AS has_focus,
                   count(s.id) AS count
            FROM goals g LEFT JOIN screenshots s ON s.goal_id = g.id
            GROUP BY g.id, g.name, g.kind, g.intent
            ORDER BY count(s.id) DESC, lower(g.name), g.kind, g.id
        """).fetchall()

        # All related accepts feedback even on items never shown in Suggestions.
        # Keep those votes in the totals, outside the shown-and-rated sample.
        feedback = db.execute("""
            WITH scopes(scope) AS (VALUES ('goals'), ('briefing')),
            activity AS (
                SELECT 'goals' AS scope, first_shown_at, rating, snoozed_until
                FROM goal_recommendations
                UNION ALL
                SELECT 'briefing', first_shown_at, rating, snoozed_until
                FROM screenshot_activity
            )
            SELECT scope,
                   count(first_shown_at) AS shown,
                   count(rating) FILTER (WHERE first_shown_at IS NOT NULL) AS rated_shown,
                   count(first_shown_at) FILTER (WHERE rating = 'useful') AS useful_shown,
                   count(*) FILTER (WHERE rating = 'useful') AS useful,
                   count(*) FILTER (WHERE rating = 'off_topic') AS off_topic,
                   count(*) FILTER (WHERE snoozed_until > %s) AS snoozed
            FROM scopes LEFT JOIN activity USING (scope)
            GROUP BY scope
        """, (now,)).fetchall()

    return {
        "summary": summary,
        "categories": categories,
        "goals": goals,
        "feedback": {row["scope"]: {k: v for k, v in row.items() if k != "scope"} for row in feedback},
    }
