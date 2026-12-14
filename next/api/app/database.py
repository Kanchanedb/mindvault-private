import psycopg
from pgvector.psycopg import register_vector
from psycopg.rows import dict_row

from .config import DATABASE_URL


def connect():
    connection = psycopg.connect(DATABASE_URL, row_factory=dict_row)
    register_vector(connection)
    return connection


def initialize_database() -> None:
    with connect() as connection:
        connection.execute("CREATE EXTENSION IF NOT EXISTS vector")
        connection.execute("CREATE EXTENSION IF NOT EXISTS pg_pinecone")
        connection.execute("""
            CREATE TABLE IF NOT EXISTS goals (
                id UUID PRIMARY KEY,
                name TEXT NOT NULL,
                kind TEXT NOT NULL CHECK (kind IN ('goal', 'project')),
                created_at TIMESTAMPTZ NOT NULL DEFAULT now()
            )
        """)
        connection.execute("CREATE UNIQUE INDEX IF NOT EXISTS goals_name_kind_idx ON goals (lower(name), kind)")
        connection.execute("""
            CREATE TABLE IF NOT EXISTS screenshots (
                id UUID PRIMARY KEY,
                original_name TEXT NOT NULL,
                stored_name TEXT NOT NULL UNIQUE,
                media_type TEXT NOT NULL,
                byte_size BIGINT NOT NULL,
                sha256 TEXT NOT NULL UNIQUE,
                imported_at TIMESTAMPTZ NOT NULL DEFAULT now(),
                extracted_text TEXT NOT NULL DEFAULT '',
                text_status TEXT NOT NULL DEFAULT 'Text extracted',
                category TEXT NOT NULL DEFAULT 'Unsorted',
                tags TEXT[] NOT NULL DEFAULT '{}',
                embedding vector(768)
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                name TEXT PRIMARY KEY,
                created_at TIMESTAMPTZ NOT NULL DEFAULT now()
            )
        """)
        connection.execute("ALTER TABLE screenshots ADD COLUMN IF NOT EXISTS why_saved TEXT NOT NULL DEFAULT ''")
        connection.execute("ALTER TABLE screenshots ADD COLUMN IF NOT EXISTS goal_id UUID REFERENCES goals(id) ON DELETE SET NULL")
        connection.execute("ALTER TABLE screenshots ADD COLUMN IF NOT EXISTS title TEXT NOT NULL DEFAULT ''")
        connection.execute("CREATE TABLE IF NOT EXISTS schema_migrations (version INTEGER PRIMARY KEY, applied_at TIMESTAMPTZ NOT NULL DEFAULT now())")
        migration = connection.execute("SELECT 1 FROM schema_migrations WHERE version = 1").fetchone()
        if not migration:
            connection.execute("ALTER TABLE screenshots ADD COLUMN IF NOT EXISTS review_status TEXT")
            connection.execute("""
                UPDATE screenshots SET review_status = CASE
                    WHEN category = 'Unsorted' THEN 'needs_review' ELSE 'suggested' END
                WHERE review_status IS NULL
            """)
            connection.execute("ALTER TABLE screenshots ALTER COLUMN review_status SET DEFAULT 'needs_review'")
            connection.execute("ALTER TABLE screenshots ALTER COLUMN review_status SET NOT NULL")
            connection.execute("ALTER TABLE screenshots ADD COLUMN IF NOT EXISTS tags_text TEXT NOT NULL DEFAULT ''")
            connection.execute("UPDATE screenshots SET tags_text = array_to_string(tags, ' ')")
            connection.execute("""
                CREATE OR REPLACE FUNCTION mindvault_sync_screenshot_tags() RETURNS trigger AS $$
                BEGIN
                    NEW.tags_text := array_to_string(NEW.tags, ' ');
                    RETURN NEW;
                END;
                $$ LANGUAGE plpgsql
            """)
            connection.execute("DROP TRIGGER IF EXISTS screenshots_sync_tags ON screenshots")
            connection.execute("""
                CREATE TRIGGER screenshots_sync_tags BEFORE INSERT OR UPDATE OF tags ON screenshots
                FOR EACH ROW EXECUTE FUNCTION mindvault_sync_screenshot_tags()
            """)
            connection.execute("""
                CREATE INDEX IF NOT EXISTS screenshots_all_fts_idx
                ON screenshots USING GIN (to_tsvector('english',
                    coalesce(extracted_text, '') || ' ' || coalesce(why_saved, '') || ' ' ||
                    coalesce(original_name, '') || ' ' || coalesce(title, '') || ' ' ||
                    coalesce(category, '') || ' ' || coalesce(tags_text, '')))
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS insight_feedback (
                    left_id UUID NOT NULL REFERENCES screenshots(id) ON DELETE CASCADE,
                    right_id UUID NOT NULL REFERENCES screenshots(id) ON DELETE CASCADE,
                    state TEXT NOT NULL CHECK (state IN ('saved', 'dismissed')),
                    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
                    PRIMARY KEY (left_id, right_id),
                    CHECK (left_id < right_id)
                )
            """)
            connection.execute("INSERT INTO schema_migrations (version) VALUES (1)")
        migration = connection.execute("SELECT 1 FROM schema_migrations WHERE version = 2").fetchone()
        if not migration:
            connection.execute("ALTER TABLE screenshots ADD COLUMN IF NOT EXISTS embedding_status TEXT")
            connection.execute("""
                UPDATE screenshots SET embedding_status = CASE
                    WHEN embedding IS NOT NULL THEN 'ready'
                    WHEN length(btrim(extracted_text)) > 0 THEN 'unavailable'
                    ELSE 'not_applicable' END
                WHERE embedding_status IS NULL
            """)
            connection.execute("ALTER TABLE screenshots ALTER COLUMN embedding_status SET DEFAULT 'pending'")
            connection.execute("ALTER TABLE screenshots ALTER COLUMN embedding_status SET NOT NULL")
            connection.execute("INSERT INTO schema_migrations (version) VALUES (2)")
        connection.execute("""
            CREATE TABLE IF NOT EXISTS topic_feedback (
                topic_id UUID PRIMARY KEY REFERENCES screenshots(id) ON DELETE CASCADE,
                state TEXT NOT NULL CHECK (state IN ('saved', 'dismissed')),
                updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
            )
        """)
        connection.execute("""
            INSERT INTO categories (name)
            VALUES ('Unsorted'), ('AI & Technology'), ('Food & Recipes'),
                   ('Business & Work'), ('Learning & Ideas')
            ON CONFLICT (name) DO NOTHING
        """)
        connection.execute("""
            INSERT INTO categories (name)
            SELECT DISTINCT btrim(category) FROM screenshots
            WHERE btrim(category) <> ''
            ON CONFLICT (name) DO NOTHING
        """)
        connection.execute("""
            CREATE INDEX IF NOT EXISTS screenshots_fts_idx
            ON screenshots USING GIN (to_tsvector('english', extracted_text))
        """)
        connection.execute("""
            CREATE INDEX IF NOT EXISTS screenshots_context_fts_idx
            ON screenshots USING GIN (to_tsvector('english', coalesce(extracted_text, '') || ' ' || coalesce(why_saved, '')))
        """)
        exists = connection.execute(
            "SELECT to_regclass('public.screenshots_embedding_idx') AS index_name"
        ).fetchone()["index_name"]
        if not exists:
            connection.execute("""
                SELECT pinecone.create_index(
                    'public.screenshots', 'embedding',
                    index_name => 'screenshots_embedding_idx', metric => 'cosine'
                )
            """)
