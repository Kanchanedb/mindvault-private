# MindVault architecture

The Mac owns one library. Safari on the Mac or iPhone opens the same application over home Wi-Fi. The browser displays originals and submits choices to the Mac. Both devices read the same ratings, goal links, briefing and history settings. Each browser remembers its own selected goal.

See [setup and usage](README.md), [retrieval and ranking rules](retrieval.md) and [product decisions](../decisions.md).

## Runtime

```mermaid
flowchart TD
    A["Mac or iPhone Safari"] -->|Home Wi-Fi HTTPS| B["FastAPI on the Mac"]
    B --> C["Built React app"]
    B --> D["Owner session and write origin checks"]
    D --> E["Capture and review"]
    D --> F["Search, map and cited Ask"]
    D --> G["Goal suggestions and daily briefing"]
    D --> H["Activity and analytics"]
    D --> P["Product evolution"]
    P -->|Read only| Q["product-evolution.md"]
    P -->|Library counts| H
    P -->|Try it live| F
    E --> I["Original image files"]
    E --> J["Local Tesseract OCR"]
    E --> K["Local Ollama"]
    F --> K
    G -->|Goal query embedding| K
    E --> L["PostgreSQL 17 on loopback"]
    F --> L
    G --> L
    H --> L
    L --> M["Full-text search, vector columns and native pg_pinecone index"]
```

[FastAPI](api/app/main.py) serves the production build from `web/dist/` and the JSON API on port 8443 in local-network mode. The optional Vite development server proxies requests to the configured backend. Run one API process for the library. The [service worker](web/public/sw.js) skips `/api/` requests. Opening the library requires a reachable Mac and an owner session.

## From saving to using an idea

1. **Capture.** The API accepts selected images or a ZIP, checks file limits and hashes, stores originals on the Mac and saves local OCR. Local Ollama can embed the extracted text plus the optional note. Missing embeddings leave text search and the original available.
2. **Retrieve.** [My library](web/src/App.jsx) separates exact filters from search. Ordinary queries combine keyword and semantic ranks. Recognized topics use [topic discovery](api/app/topic_search.py) across the library, including unassigned screenshots. [Map groups](api/app/topics.py) compare stored vectors and identify repeated captures.
3. **Ask.** The chat route distinguishes browsing requests, whole-library themes and factual questions. [Ask](api/app/ask.py) selects source passages for factual answers. [Grounding](api/app/grounding.py) and [verification](api/app/fact_verifier.py) check saved evidence. The UI filters citations to the numbers used in the response. [Themes](api/app/theme_answer.py) draw from recurring groups.
4. **Recommend.** [Goal suggestions](api/app/recommendations.py) rank eligible items using goal context, timing and similar feedback. [All related](web/src/GoalSuggestions.jsx) retains discoverable matches even when the owner snoozes or rejects a suggestion. A rating never moves an original between goals.
5. **Resurface.** The [daily briefing](api/app/briefing.py) selects from local OCR and existing vectors. It can work without an active model, annotations or goals. The Mac serializes simultaneous first visits with a PostgreSQL transaction lock. The first eligible selection is shared for the day. Later loads rebuild the cards from current originals and feedback. Previous days’ picks expire on the next load.
6. **Learn and measure.** [Activity](api/app/activity.py) records deliberate opens, explicit choices and reminder timing. Ranking changes are bounded and reversible. [Analytics](api/app/analytics.py) reads counts directly from the local database. No external analytics service or model training is involved.

### Product decision history

The footer opens [Product evolution](web/src/ProductEvolution.jsx). The web build bundles the [illustrated chapters](web/src/EvolutionStory.jsx). A [read-only parser](api/app/evolution.py) loads the [versioned decision record](../product-evolution.md) at request time. The browser filters milestones by chapter, area and text. The timeline endpoint and Markdown download use only this record.

The signed-in page refreshes counts from `/api/analytics` every 15 seconds while visible. [Try it live](web/src/EvolutionLive.jsx) requests recent saves or search results on demand and looks up neighbors on the topic map. Ask uses the same chat endpoint and citation handling as the main app. Opening an original follows the owner's open history setting. The example illustrations contain no library data.

## What persists

[Startup](api/app/database.py) initializes extensions before opening vector-aware connections. Existing goal feedback gains additional columns without replacing ratings or display dates. Restarting the server keeps these records in PostgreSQL.

| Record | Contents and scope |
|---|---|
| `screenshots`, `categories`, `goals` | Original file reference, text, note, embedding, optional goal or project link, link date and the goal’s optional focus |
| `goal_recommendations` | One row per goal and screenshot. First and latest qualifying display, rating, snooze, Applied date, goal-context open count and latest open |
| `screenshot_activity` | One row per screenshot. Library-wide open count and latest open, plus daily briefing display dates, rating, Applied date and snooze |
| `daily_briefing_items` | Day, position, kind and references to the main screenshot, optional companion and goal. No copies of OCR or images |
| `learning_preferences` | One owner setting shared across devices. `remember_opens` starts enabled |
| `feedback_events` | Explicit goal and briefing actions, time, screenshot ID and optional goal ID. The UI resolves current titles and shows the last 20 events. The log remains until cleared or its source is deleted |
| `topic_feedback`, `insight_feedback` | Separate decisions to save or dismiss topic groups and pair connections |

Deleting a screenshot cascades to its ratings, open counts, explicit activity events and primary daily picks. A removed companion leaves no valid pair to show. Original images stay outside the repository’s tracked code. A Git push does not back up the library, credentials or local database volume.

## API and UI contract

All paths below require owner sign-in. Writes also require an allowed origin. The [web application](web/src/App.jsx) uses relative URLs on both devices.

| Request | Effect |
|---|---|
| `GET /api/assets` or `GET /api/search` | Browse, search, restrict, sort and page. An exact goal filter tests the stored link. |
| `POST /api/chat` and `GET /api/topics` | Return answers with evidence, a library search handoff, or the topic graph. |
| `GET /api/goals/{id}/recommendations` | Return the full related list, up to three suggestions, history, focus and thresholds. Fetching alone records no impressions. |
| `PUT /api/goals/{id}/intent` | Change or clear the optional focus. |
| `PUT /api/goals/{id}/recommendations/{asset_id}` | Save a goal choice, display, link or undo. A stale request to transfer or remove another goal’s link returns 409. |
| `GET /api/briefing` | Select or reopen today’s cards and return the next Mac midnight and briefing feedback history. |
| `PUT /api/briefing/{asset_id}` | Record a display or change the primary card’s feedback. |
| `POST /api/assets/{asset_id}/opened` | Count a successfully loaded original once per deliberate preview, with an optional goal context. Returns `recorded: false` when paused. |
| `GET /api/activity` and `PUT /api/activity` | Read preferences, total opens and recent actions. Apply `pause`, `resume`, `clear_opens` or `clear_log`. |
| `GET /api/analytics` | Return whole-library counts, category and goal breakdowns and two feedback summaries. No OCR excerpts or note contents are returned. |
| `GET /api/product-evolution` | Return the timeline and open decisions. Add `?download=true` for the source Markdown. |

## How to interpret the numbers

- **Shown** requires [40% of the card in an active tab for 700 ms](web/src/useCardVisibility.js). The server prevents repeated views from extending the same seven-day display cycle. A view of All related never starts this timer.
- **Opened** in [Analytics](web/src/LibraryAnalytics.jsx) counts distinct screenshots. [Activity](web/src/ActivityHistory.jsx) counts all deliberate opens. Pause prevents new counts. Clear removes counts and last-open dates from both scopes. Neither action removes ratings or the display timers.
- **Useful percentage** counts current Useful ratings among currently rated items with a recorded display. For example, if ten items appeared and two received Useful and one Off topic, the share is 2/3. An extra Useful vote in All related on an unseen item increases the total votes only. Each goal and screenshot pair counts once. Briefing feedback counts each screenshot once across dates.
- **Applied** counts distinct screenshots with at least one active Applied mark. It records a choice by the owner. Determining whether an idea changed a decision or achieved a goal requires a separate outcome record.
- **Recent feedback** is an action history. Undo changes the current choice and records the reversal. Clearing the log keeps the current choices. Removing a current choice requires its undo control.

## Release checks and limits

Run the [API tests, web build and quality checks](README.md#tests-and-build). With disposable data, compare All related with the exact goal filter, rate and undo a result, open an original twice, pause history, then restart. Check for the same daily picks, saved feedback and correct Analytics counts. Test both desktop and narrow layouts and verify real iPhone Safari separately.

The [recommendation evaluation](api/eval/recommendation_quality.py) uses invented examples with and without goal links. Real relevance still needs the owner’s ratings. Pairwise map calculations can grow quadratically with library size. Measure them before expanding beyond a personal library. Background notifications, cross-network sync, automated backups and outcome tracking remain future work.
