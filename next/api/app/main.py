import io
import time
import uuid
import zipfile
from contextlib import asynccontextmanager
from pathlib import Path, PurePosixPath
from typing import Literal

from fastapi import FastAPI, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .activity import activity_summary, change_activity, log_feedback, record_open, update_briefing
from .analytics import library_analytics
from .ask import answer_from_library
from .briefing import daily_briefing
from .auth import SESSION_COOKIE, SESSION_MAX_AGE, create_session, password_is_configured, valid_session, verify_owner_password
from .config import ALLOWED_HOSTS, MAX_UPLOAD_BYTES, TRUSTED_ORIGINS, UPLOAD_DIR, WEB_DIST_DIR
from .database import connect, initialize_database
from .evolution import RECORD, timeline
from .recommendations import update_recommendation
from .topic_search import find_topic, recommendations_for_goal, screenshot_query, topic_search
from .topics import library_topics
from .theme_answer import answer_library_themes
from .theme_intent import is_library_theme_question
from .services import (
    extract_text_with_status,
    hybrid_search,
    proactive_connection,
    save_embedding,
    sha256,
    suggest_category,
)

ALLOWED_TYPES = {"image/png", "image/jpeg", "image/webp"}
MEDIA_BY_SUFFIX = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}
MAX_ZIP_BYTES = 100 * 1024 * 1024
MAX_ZIP_EXPANDED_BYTES = 250 * 1024 * 1024
MAX_ZIP_IMAGES = 100
PAGE_SIZE = 24
LOGIN_FAILURE_LIMIT = 5
LOGIN_LOCK_SECONDS = 15 * 60
login_failures: dict[str, list[float]] = {}


@asynccontextmanager
async def lifespan(_: FastAPI):
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    initialize_database()
    yield


app = FastAPI(title="MindVault API", version="0.1.0", lifespan=lifespan)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=ALLOWED_HOSTS)


@app.middleware("http")
async def protect_local_api(request: Request, call_next):
    path = request.url.path
    if path.startswith("/api/"):
        public_paths = {"/api/health", "/api/auth/status", "/api/auth/login", "/api/auth/logout"}
        if path not in public_paths and not valid_session(request.cookies.get(SESSION_COOKIE)):
            return JSONResponse({"detail": "Sign in to MindVault to continue."}, status_code=401)
        if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
            origin = request.headers.get("origin")
            expected = f"{request.url.scheme}://{request.url.netloc}"
            if not origin or (origin.rstrip("/") != expected and origin.rstrip("/") not in TRUSTED_ORIGINS):
                return JSONResponse({"detail": "This request must come from the MindVault page."}, status_code=403)
    return await call_next(request)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def web_app():
    index = WEB_DIST_DIR / "index.html"
    if not index.is_file():
        return HTMLResponse("Build the web app with `npm run build` in next/web before starting MindVault.", status_code=503)
    return HTMLResponse(index.read_text())


if (WEB_DIST_DIR / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=WEB_DIST_DIR / "assets"), name="web-assets")

if (WEB_DIST_DIR / "icons").is_dir():
    app.mount("/icons", StaticFiles(directory=WEB_DIST_DIR / "icons"), name="web-icons")

if (WEB_DIST_DIR / "manifest.webmanifest").is_file():
    @app.get("/manifest.webmanifest", include_in_schema=False)
    def web_manifest():
        return FileResponse(WEB_DIST_DIR / "manifest.webmanifest", media_type="application/manifest+json")

@app.get("/sw.js", include_in_schema=False)
def service_worker():
    file = WEB_DIST_DIR / "sw.js"
    if not file.is_file():
        raise HTTPException(404, "Service worker is not present in this build.")
    return FileResponse(file, media_type="application/javascript")


class LoginRequest(BaseModel):
    password: str = Field(min_length=1, max_length=1024)


class InsightFeedback(BaseModel):
    left_id: uuid.UUID
    right_id: uuid.UUID
    state: str = Field(pattern="^(saved|dismissed)$")


class TopicFeedback(BaseModel):
    state: str = Field(pattern="^(saved|dismissed)$")


class UpdateScreenshot(BaseModel):
    title: str = Field(default="", max_length=120)
    extracted_text: str = Field(max_length=100_000)
    why_saved: str = Field(default="", max_length=2000)
    goal_id: uuid.UUID | None = None
    category: str = Field(default="Unsorted", max_length=80)
    tags: list[str] = Field(default_factory=list, max_length=20)


class CreateCategory(BaseModel):
    name: str = Field(min_length=1, max_length=80)


class CreateGoal(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    kind: str = Field(pattern="^(goal|project)$")


class GoalIntent(BaseModel):
    intent: str = Field(max_length=300)


class RecommendationAction(BaseModel):
    action: Literal["shown", "link", "unlink", "useful", "off_topic", "clear_rating", "snooze",
                    "unsnooze", "applied", "clear_applied", "clear_opens"]


class BriefingAction(BaseModel):
    action: Literal["shown", "useful", "off_topic", "clear_rating", "snooze", "unsnooze", "applied", "clear_applied"]


class OpenContext(BaseModel):
    goal_id: uuid.UUID | None = None


class ActivitySetting(BaseModel):
    action: Literal["pause", "resume", "clear_opens", "clear_log"]


class AskQuestion(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


def screenshot_row(row: dict) -> dict:
    row["id"] = str(row["id"])
    if row.get("goal_id"):
        row["goal_id"] = str(row["goal_id"])
    row.pop("embedding", None)
    return row


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/auth/status")
def auth_status(request: Request):
    return {
        "configured": password_is_configured(),
        "authenticated": valid_session(request.cookies.get(SESSION_COOKIE)),
    }


@app.post("/api/auth/login")
def auth_login(request: Request, credentials: LoginRequest):
    if not password_is_configured():
        raise HTTPException(503, "Set the owner password with `python -m app.auth_cli set-password` first.")
    address = request.client.host if request.client else "unknown"
    now = time.time()
    recent = [stamp for stamp in login_failures.get(address, []) if now - stamp < LOGIN_LOCK_SECONDS]
    login_failures[address] = recent
    if len(recent) >= LOGIN_FAILURE_LIMIT:
        raise HTTPException(429, "Too many sign-in attempts. Wait 15 minutes and try again.")
    if not verify_owner_password(credentials.password):
        login_failures[address].append(now)
        raise HTTPException(401, "That password did not match.")
    login_failures.pop(address, None)
    response = JSONResponse({"ok": True})
    response.set_cookie(
        SESSION_COOKIE, create_session(), max_age=SESSION_MAX_AGE, path="/",
        secure=True, httponly=True, samesite="strict",
    )
    return response


@app.post("/api/auth/logout")
def auth_logout():
    response = JSONResponse({"ok": True})
    response.delete_cookie(SESSION_COOKIE, path="/", secure=True, httponly=True, samesite="strict")
    return response


@app.get("/api/product-evolution")
def product_evolution(download: bool = False):
    if not RECORD.is_file():
        raise HTTPException(404, "The product decision record is missing from this checkout.")
    if download:
        return FileResponse(RECORD, media_type="text/markdown", filename=RECORD.name)
    return timeline(RECORD.read_text(encoding="utf-8"))


@app.get("/api/categories")
def list_categories():
    with connect() as connection:
        rows = connection.execute("SELECT name FROM categories ORDER BY lower(name), name").fetchall()
    return {"items": [row["name"] for row in rows]}


@app.post("/api/categories")
def create_category(request: CreateCategory):
    name = request.name.strip()
    if not name:
        raise HTTPException(422, "Category name cannot be empty.")
    with connect() as connection:
        existing = connection.execute(
            "SELECT name FROM categories WHERE lower(name)=lower(%s) LIMIT 1", (name,)
        ).fetchone()
        if existing:
            return {"name": existing["name"], "created": False}
        connection.execute("INSERT INTO categories (name) VALUES (%s)", (name,))
    return {"name": name, "created": True}


@app.get("/api/goals")
def list_goals():
    with connect() as connection:
        rows = connection.execute("""
            SELECT g.id, g.name, g.kind, COUNT(s.id)::int AS screenshot_count
            FROM goals g
            LEFT JOIN screenshots s ON s.goal_id = g.id
            GROUP BY g.id
            ORDER BY g.kind, lower(g.name)
        """).fetchall()
    return {"items": [{**row, "id": str(row["id"])} for row in rows]}


@app.post("/api/goals")
def create_goal(request: CreateGoal):
    name = request.name.strip()
    if not name:
        raise HTTPException(422, "Name cannot be empty.")
    with connect() as connection:
        row = connection.execute("""
            INSERT INTO goals (id, name, kind) VALUES (%s, %s, %s)
            ON CONFLICT (lower(name), kind) DO UPDATE SET name=goals.name
            RETURNING id, name, kind, (xmax = 0) AS created
        """, (uuid.uuid4(), name, request.kind)).fetchone()
    row["id"] = str(row["id"])
    return row


@app.put("/api/goals/{goal_id}/intent")
def save_goal_intent(goal_id: uuid.UUID, update: GoalIntent):
    with connect() as connection:
        row = connection.execute(
            "UPDATE goals SET intent=%s WHERE id=%s RETURNING intent", (update.intent.strip(), goal_id)
        ).fetchone()
    if not row:
        raise HTTPException(404, "This goal or project no longer exists.")
    return row


@app.get("/api/goals/{goal_id}/recommendations")
def get_recommendations(goal_id: uuid.UUID):
    with connect() as connection:
        goal = connection.execute(
            "SELECT id::text, name, kind, intent FROM goals WHERE id=%s", (goal_id,)
        ).fetchone()
    if not goal:
        raise HTTPException(404, "This goal or project no longer exists.")
    return recommendations_for_goal(goal)


@app.put("/api/goals/{goal_id}/recommendations/{asset_id}")
def record_recommendation(goal_id: uuid.UUID, asset_id: uuid.UUID, update: RecommendationAction):
    with connect() as connection:
        row = connection.execute("""
            SELECT s.goal_id FROM screenshots s JOIN goals g ON g.id=%s
            WHERE s.id=%s FOR UPDATE OF s
        """, (goal_id, asset_id)).fetchone()
        if not row:
            raise HTTPException(404, "This goal or screenshot is no longer available.")
        # A rating describes relevance to this goal even when the original is
        # filed elsewhere. Only explicit link operations can change ownership.
        if update.action == "link" and row["goal_id"] and row["goal_id"] != goal_id:
            raise HTTPException(409, "This screenshot is linked elsewhere. Refresh your suggestions.")
        if update.action == "unlink" and row["goal_id"] != goal_id:
            raise HTTPException(409, "This screenshot is no longer linked here. Refresh your suggestions.")
        update_recommendation(connection, goal_id, asset_id, update.action)
        log_feedback(connection, asset_id, update.action, goal_id)
    return {"ok": True}


@app.get("/api/analytics")
def get_analytics():
    return library_analytics()


@app.get("/api/briefing")
def get_briefing():
    return daily_briefing()


@app.put("/api/briefing/{asset_id}")
def record_briefing_feedback(asset_id: uuid.UUID, update: BriefingAction):
    with connect() as connection:
        update_briefing(connection, asset_id, update.action)
    return {"ok": True}


@app.post("/api/assets/{asset_id}/opened")
def opened_screenshot(asset_id: uuid.UUID, context: OpenContext):
    with connect() as connection:
        return {"recorded": record_open(connection, asset_id, context.goal_id)}


@app.get("/api/activity")
def get_activity():
    with connect() as connection:
        return activity_summary(connection)


@app.put("/api/activity")
def update_activity(setting: ActivitySetting):
    with connect() as connection:
        return change_activity(connection, setting.action)


def list_asset_page(q: str = "", page: int = 1, category: str = "all", sort_by: str = "newest", goal_id: uuid.UUID | None = None) -> dict:
    page = max(1, page)
    if category != "all" and len(category) > 80:
        raise HTTPException(422, "Category filter is too long.")
    if sort_by not in {"newest", "oldest", "title", "relevance"}:
        raise HTTPException(422, "Choose a supported sort order.")
    with connect() as connection:
        summary = connection.execute("""
            SELECT COUNT(*) AS total_count,
                   COUNT(DISTINCT category) FILTER (WHERE category <> 'Unsorted') AS category_count
            FROM screenshots
        """).fetchone()
    if q.strip():
        topic = find_topic(q.strip(), list_goals()["items"])
        rows = topic_search(topic) if topic else hybrid_search(q.strip(), limit=max(1, summary["total_count"]))
        if category != "all":
            rows = [row for row in rows if row.get("category") == category]
        if goal_id:
            rows = [row for row in rows if str(row.get("goal_id") or "") == str(goal_id)]
        if sort_by == "title":
            rows.sort(key=lambda row: (row.get("title") or row["original_name"]).casefold())
        elif sort_by == "newest":
            rows.sort(key=lambda row: row.get("imported_at"), reverse=True)
        elif sort_by == "oldest":
            rows.sort(key=lambda row: row.get("imported_at"))
        matching_count = len(rows)
        rows = rows[(page - 1) * PAGE_SIZE:page * PAGE_SIZE]
    else:
        conditions = []
        params = []
        if category != "all":
            conditions.append("s.category = %s")
            params.append(category)
        if goal_id:
            conditions.append("s.goal_id = %s")
            params.append(goal_id)
        where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
        order = {
            "newest": "s.imported_at DESC",
            "oldest": "s.imported_at ASC",
            "title": "lower(CASE WHEN s.title <> '' THEN s.title ELSE s.original_name END) ASC",
            "relevance": "s.imported_at DESC",
        }[sort_by]
        with connect() as connection:
            count_row = connection.execute(f"SELECT COUNT(*) AS count FROM screenshots s {where}", tuple(params)).fetchone()
            matching_count = count_row["count"]
            rows = connection.execute(f"""
                SELECT s.id, s.title, s.original_name, s.stored_name, s.media_type, s.byte_size, s.imported_at,
                       s.extracted_text, s.why_saved, s.goal_id, g.name AS goal_name, g.kind AS goal_kind,
                       s.text_status, s.category, s.tags, s.review_status, s.embedding_status
                FROM screenshots s LEFT JOIN goals g ON g.id=s.goal_id
                {where} ORDER BY {order} LIMIT %s OFFSET %s
            """, (*params, PAGE_SIZE, (page - 1) * PAGE_SIZE)).fetchall()
    return {
        "items": [screenshot_row(row) for row in rows],
        "total_count": matching_count,
        "library_total_count": summary["total_count"],
        "category_count": summary["category_count"],
        "page": page,
        "page_size": PAGE_SIZE,
        "page_count": (matching_count + PAGE_SIZE - 1) // PAGE_SIZE,
    }


@app.get("/api/assets")
def list_assets(
    q: str = Query(default="", max_length=300),
    page: int = Query(default=1, ge=1, le=100_000),
    category: str = Query(default="all", max_length=80),
    sort_by: str = Query(default="newest"),
    goal_id: uuid.UUID | None = Query(default=None),
):
    return list_asset_page(q, page, category, sort_by, goal_id)


@app.get("/api/search")
def search(
    q: str = Query(min_length=1, max_length=300),
    page: int = Query(default=1, ge=1, le=100_000),
    category: str = Query(default="all", max_length=80),
    sort_by: str = Query(default="relevance"),
    goal_id: uuid.UUID | None = Query(default=None),
):
    return list_asset_page(q, page, category, sort_by, goal_id)


@app.post("/api/assets")
async def import_screenshot(file: UploadFile = File(...), why_saved: str = Form(default="", max_length=2000), goal_id: str = Form(default="")):
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "Screenshot must be 20 MB or smaller.")
    return import_image(content, file.filename or "screenshot", file.content_type or "", why_saved, parse_goal_id(goal_id))


def parse_goal_id(value: str) -> uuid.UUID | None:
    if not value.strip():
        return None
    try:
        return uuid.UUID(value)
    except ValueError as exc:
        raise HTTPException(422, "Choose a valid goal or project.") from exc


def import_image(content: bytes, original_name: str, media_type: str, why_saved: str = "", goal_id: uuid.UUID | None = None) -> dict:
    if media_type not in ALLOWED_TYPES:
        raise HTTPException(415, "Choose a PNG, JPEG, or WebP screenshot.")
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "Each screenshot must be 20 MB or smaller.")
    valid_magic = (
        (media_type == "image/png" and content.startswith(b"\x89PNG\r\n\x1a\n"))
        or (media_type == "image/jpeg" and content.startswith(b"\xff\xd8\xff"))
        or (media_type == "image/webp" and content.startswith(b"RIFF") and content[8:12] == b"WEBP")
    )
    if not valid_magic:
        raise HTTPException(400, "The selected file does not match its image type.")
    digest = sha256(content)
    with connect() as connection:
        duplicate = connection.execute("SELECT id FROM screenshots WHERE sha256=%s", (digest,)).fetchone()
    if duplicate:
        return {"id": str(duplicate["id"]), "duplicate": True}

    asset_id = uuid.uuid4()
    filename = Path(original_name.replace("\\", "/")).name[:255] or "screenshot"
    suffix = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp"}[media_type]
    stored_name = f"{asset_id}{suffix}"
    path = UPLOAD_DIR / stored_name
    path.write_bytes(content)
    text, status = extract_text_with_status(path)
    category = suggest_category(text)
    try:
        with connect() as connection:
            connection.execute("""
                INSERT INTO screenshots
                    (id, original_name, stored_name, media_type, byte_size, sha256, extracted_text, text_status, category, why_saved, goal_id, review_status)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (asset_id, filename, stored_name, media_type, len(content), digest, text, status, category, why_saved.strip(), goal_id,
                  "suggested" if category != "Unsorted" else "needs_review"))
    except Exception:
        path.unlink(missing_ok=True)
        raise
    save_embedding(str(asset_id), text, why_saved)
    return {"id": str(asset_id), "original_name": filename, "text_status": status, "category": category, "duplicate": False}


@app.post("/api/import-zip")
async def import_zip(file: UploadFile = File(...), why_saved: str = Form(default="", max_length=2000), goal_id: str = Form(default="")):
    if not (file.filename or "").lower().endswith(".zip"):
        raise HTTPException(415, "Choose a ZIP archive of screenshots.")
    content = await file.read(MAX_ZIP_BYTES + 1)
    if len(content) > MAX_ZIP_BYTES:
        raise HTTPException(413, "ZIP archive must be 100 MB or smaller.")
    try:
        archive = zipfile.ZipFile(io.BytesIO(content))
    except zipfile.BadZipFile as exc:
        raise HTTPException(400, "That file is not a readable ZIP archive.") from exc
    selected_goal_id = parse_goal_id(goal_id)
    total_expanded = 0
    imported = []
    skipped = 0
    with archive:
        infos = archive.infolist()
        if len(infos) > MAX_ZIP_IMAGES * 10:
            raise HTTPException(413, "ZIP contains too many entries.")
        candidates = []
        for info in infos:
            if info.is_dir():
                continue
            normalized = info.filename.replace("\\", "/")
            member_path = PurePosixPath(normalized)
            if normalized.startswith("/") or ".." in member_path.parts or (info.external_attr >> 16) & 0o170000 == 0o120000:
                skipped += 1
                continue
            name = member_path.name
            media_type = MEDIA_BY_SUFFIX.get(Path(name).suffix.lower())
            if not media_type:
                skipped += 1
                continue
            if info.file_size > MAX_UPLOAD_BYTES:
                skipped += 1
                continue
            total_expanded += info.file_size
            if total_expanded > MAX_ZIP_EXPANDED_BYTES:
                raise HTTPException(413, "Expanded images exceed the 250 MB archive limit.")
            candidates.append((info, name, media_type))
        if len(candidates) > MAX_ZIP_IMAGES:
            raise HTTPException(413, "ZIP may contain at most 100 supported screenshots.")
        for info, name, media_type in candidates:
            raw = archive.read(info)
            try:
                imported.append(import_image(raw, name, media_type, why_saved, selected_goal_id))
            except HTTPException:
                skipped += 1
                continue
    return {"items": imported, "skipped": skipped}


@app.get("/api/assets/{asset_id}/image")
def get_image(asset_id: uuid.UUID):
    with connect() as connection:
        row = connection.execute("SELECT stored_name, media_type FROM screenshots WHERE id=%s", (asset_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Screenshot not found.")
    return FileResponse(UPLOAD_DIR / row["stored_name"], media_type=row["media_type"])


@app.delete("/api/assets/{asset_id}")
def delete_screenshot(asset_id: uuid.UUID):
    with connect() as connection:
        row = connection.execute("DELETE FROM screenshots WHERE id=%s RETURNING stored_name", (asset_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Screenshot not found.")
    (UPLOAD_DIR / row["stored_name"]).unlink(missing_ok=True)
    return {"ok": True}


@app.post("/api/assets/{asset_id}/ocr")
def retry_ocr(asset_id: uuid.UUID):
    with connect() as connection:
        row = connection.execute("SELECT stored_name, extracted_text, why_saved FROM screenshots WHERE id=%s", (asset_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Screenshot not found.")
    if row["extracted_text"].strip():
        raise HTTPException(409, "Text is already present; it was left unchanged.")
    text, status = extract_text_with_status(UPLOAD_DIR / row["stored_name"])
    if not text:
        code = 503 if status == "OCR unavailable" else 504 if status == "OCR timed out" else 422
        raise HTTPException(code, f"{status}. Check the local OCR setup and try again.")
    category = suggest_category(text)
    with connect() as connection:
        connection.execute("""
            UPDATE screenshots
            SET extracted_text=%s, text_status=%s, category=%s,
                review_status=CASE WHEN %s = 'Unsorted' THEN 'needs_review' ELSE 'suggested' END
            WHERE id=%s
        """, (text, status, category, category, asset_id))
    save_embedding(str(asset_id), text, row["why_saved"])
    return {"ok": True, "text_status": status}


@app.post("/api/assets/{asset_id}/embedding")
def retry_embedding(asset_id: uuid.UUID):
    with connect() as connection:
        row = connection.execute("SELECT extracted_text, why_saved FROM screenshots WHERE id=%s", (asset_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Screenshot not found.")
    if not row["extracted_text"].strip():
        raise HTTPException(422, "Correct or extract screenshot text before creating an embedding.")
    status = save_embedding(str(asset_id), row["extracted_text"], row["why_saved"])
    return {"ok": status == "ready", "embedding_status": status}


@app.put("/api/assets/{asset_id}")
def update_screenshot(asset_id: uuid.UUID, update: UpdateScreenshot):
    tags = [tag.strip()[:50] for tag in update.tags if tag.strip()][:20]
    with connect() as connection:
        row = connection.execute("""
            UPDATE screenshots
            SET title=%s, extracted_text=%s,
                text_status=CASE WHEN length(btrim(%s)) > 0 THEN 'Text extracted' ELSE 'No text detected' END,
                category=%s, tags=%s, review_status='confirmed',
                why_saved=%s, goal_linked_at=CASE WHEN goal_id IS DISTINCT FROM %s::uuid THEN now() ELSE goal_linked_at END,
                goal_id=%s
            WHERE id=%s
            RETURNING id
        """, (update.title.strip(), update.extracted_text, update.extracted_text, update.category.strip() or "Unsorted",
              tags, update.why_saved.strip(), update.goal_id, update.goal_id, asset_id)).fetchone()
    if not row:
        raise HTTPException(404, "Screenshot not found.")
    save_embedding(str(asset_id), update.extracted_text, update.why_saved)
    return {"ok": True}


@app.post("/api/chat")
def ask_mindvault(request: AskQuestion):
    question = request.question.strip()
    if is_library_theme_question(question):
        return answer_library_themes(library_topics())
    query = screenshot_query(question)
    if query:
        # A request to browse is a library search. Inferred neighbors must
        # never be presented as citations supporting an answer.
        page = list_asset_page(q=query, sort_by="relevance")
        count = page["total_count"]
        if count:
            noun = "screenshot" if count == 1 else "screenshots"
            return {"answer": f"I found {count} matching {noun} for “{query}”.",
                    "library_search": {"query": query, "count": count}, "sources": []}
        return {"answer": f"I couldn't find any matching screenshots for “{query}”.", "sources": []}
    matches = hybrid_search(question, limit=5) if question else []
    return answer_from_library(question, matches)


@app.get("/api/insight")
def get_proactive_connection():
    return proactive_connection()


@app.get("/api/topics")
def get_library_topics():
    return library_topics()


@app.put("/api/topics/{topic_id}/feedback")
def set_topic_feedback(topic_id: uuid.UUID, feedback: TopicFeedback):
    with connect() as connection:
        row = connection.execute("""
            INSERT INTO topic_feedback (topic_id, state)
            SELECT id, %s FROM screenshots WHERE id = %s
            ON CONFLICT (topic_id) DO UPDATE SET state = EXCLUDED.state, updated_at = now()
            RETURNING state
        """, (feedback.state, topic_id)).fetchone()
    if not row:
        raise HTTPException(404, "This topic is no longer in the library.")
    return {"state": row["state"]}


@app.post("/api/insight/feedback")
def save_insight_feedback(feedback: InsightFeedback):
    left_id, right_id = sorted((feedback.left_id, feedback.right_id))
    if left_id == right_id:
        raise HTTPException(422, "A connection needs two different screenshots.")
    with connect() as connection:
        exists = connection.execute(
            "SELECT count(*) AS count FROM screenshots WHERE id = ANY(%s)", ([left_id, right_id],)
        ).fetchone()["count"]
        if exists != 2:
            raise HTTPException(404, "One of the connection screenshots is no longer in the library.")
        connection.execute("""
            INSERT INTO insight_feedback (left_id, right_id, state)
            VALUES (%s, %s, %s)
            ON CONFLICT (left_id, right_id) DO UPDATE SET state=EXCLUDED.state, updated_at=now()
        """, (left_id, right_id, feedback.state))
    return {"ok": True, "state": feedback.state}


@app.get("/{asset_path:path}", include_in_schema=False)
def web_fallback(asset_path: str):
    # Serve the SPA shell only for navigations; never expose arbitrary local files.
    if asset_path.startswith("api/") or "." in Path(asset_path).name:
        raise HTTPException(404, "Not found.")
    index = WEB_DIST_DIR / "index.html"
    if not index.is_file():
        raise HTTPException(404, "Web app is not built.")
    return HTMLResponse(index.read_text())
