# MindVault architecture

The Mac owns one library. Safari on the Mac or iPhone opens the same application over home Wi-Fi. The browser displays originals and submits choices to the Mac. Both devices read the same ratings, goal links, briefing, history settings, actions and outcomes. Each browser remembers its own selected goal.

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
    D --> V["Apply and Track"]
    F -->|Selected originals and cited answers| V
    V -->|Optional editable proposal| K
    V -->|Owner-approved actions and results| L
    V -->|Due reviews and optional feedback| G
    V -->|Knowledge impact counts| H
    D --> P["Product evolution"]
    P -->|Read only| Q["product-evolution.md"]
    P -->|Library counts| H
    P -->|Try it live| F
    P -->|Use a result or cited answer| V
    D --> R["Manage categories"]
    R -->|Draft rules from confirmed examples| K
    R -->|Approved changes| N
    R --> T["Category ideas"]
    T -->|Optional naming from recurring terms| K
    T -->|Hidden and approved groups| L
    N --> U["Replay category decisions"]
    U -->|Read confirmations and dismissals| L
    E --> I["Original image files"]
    E --> J["Local Tesseract OCR"]
    E --> K["Local Ollama"]
    E --> N["Category profiles, matching and review"]
    E -->|Selected images only| O["Local Qwen3-VL description and topics"]
    O -->|Separate visual context| N
    O -->|Saved clues and a separate vector for retrieval| F
    N -->|Category profile embedding| K
    N -->|Labels, examples and decisions| L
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
2. **Retrieve.** [My library](web/src/App.jsx) separates exact filters from search. Ordinary queries combine keyword and semantic ranks with [visual matches](api/app/visual_retrieval.py) for analyzed images. Recognized topics use [topic discovery](api/app/topic_search.py) across the library, including unassigned screenshots. [Map groups](api/app/topics.py) compare stored vectors and identify repeated captures.
3. **Ask.** The chat route distinguishes browsing requests, whole-library themes and factual questions. [Ask](api/app/ask.py) selects source passages for factual answers. [Grounding](api/app/grounding.py) and [verification](api/app/fact_verifier.py) check saved evidence. The UI filters citations to the numbers used in the response. [Themes](api/app/theme_answer.py) draw from recurring groups.
4. **Recommend.** [Goal suggestions](api/app/recommendations.py) rank eligible items using goal context, timing and similar feedback. [All related](web/src/GoalSuggestions.jsx) retains discoverable matches even when the owner snoozes or rejects a suggestion. A rating never moves an original between goals.
5. **Resurface.** The [daily briefing](api/app/briefing.py) selects from local OCR and existing vectors. It can work without an active model, annotations or goals. The Mac serializes simultaneous first visits with a PostgreSQL transaction lock. The first eligible selection is shared for the day. Later loads rebuild the cards from current originals and feedback. Previous days’ picks expire on the next load.
6. **Learn and measure.** [Activity](api/app/activity.py) records deliberate opens, explicit choices and reminder timing. Ranking changes are bounded and reversible. [Analytics](api/app/analytics.py) reads counts directly from the local database. No external analytics service or model training is involved.
7. **Apply.** The owner can [create an action](#actions-and-outcomes) from saved sources or a cited reply. A task, decision, draft or experiment keeps its own review date and optional goal.
8. **Track.** Home lists due reviews separately from screenshot suggestions. Recording a result removes that reminder and updates [Knowledge impact](#how-to-interpret-the-numbers). Only an explicit opt-in can change recommendation priority.

## Actions and outcomes

The [Actions editor](web/src/Actions.jsx) accepts one to twenty saved screenshots. Topic cards start with up to five distinct examples. The cited answer path saves the question, answer and citations as displayed. Only sources cited in the answer reach the editor. Source order and original citation numbers are preserved. Each action can have one optional goal or project independently of its screenshots.

The [actions API](api/app/actions.py) validates the referenced IDs on the Mac. Suggestion generation releases database locks before calling [local structured chat](api/app/local_chat.py). The model receives bounded excerpts, titles, notes, optional goal context and any cited answer as untrusted data. It returns only a title and details. Redirects, proxies and remote models are disabled. An unavailable model or unusable response returns a labeled template. Saving is a separate transaction that rechecks the sources. A client UUID guards against duplicate submissions. Edits and lifecycle changes lock the action and check its version. A stale write returns HTTP 409.

```mermaid
stateDiagram-v2
    [*] --> Open: Create
    Open --> AwaitingReview: Mark done
    Open --> Completed: Record outcome
    AwaitingReview --> Completed: Record outcome
    Open --> Cancelled: Cancel
    Cancelled --> Open: Reopen
    AwaitingReview --> Open: Reopen
    Completed --> Open: Reopen and clear result
    Completed --> Completed: Correct outcome
```

The Mac computes due dates from its local calendar. Only open and awaiting-review actions with a date on or before today are due. Home reads the three oldest due reviews separately from its daily screenshot choices. The complete list remains available in Actions. A seven-day postponement changes the date. Finishing a plan preserves the chosen review date. A recorded outcome ends reminders. Reopening clears the result and starts a new seven-day review period.

An optional outcome signal is read from current rows at ranking time. Editing, reopening or deleting an action therefore updates its contribution without retraining or writing a rating. See [ranking and scope](retrieval.md#how-feedback-affects-ranking).

## Category review

PostgreSQL supplies the category list, each profile's keywords and description, its origin and its filing setting. Migration 3 imports [starter data](api/app/starter_categories.json) once, fills only missing starter keywords and preserves explicitly cleared lists. Older custom profiles without saved keywords begin automatic filing at upgrade time. Previously edited profiles keep their settings. A new custom profile defaults to automatic filing. An edit that omits that setting retains it. A restart never reseeds categories.

[Category review](web/src/CategoryReview.jsx) asks the Mac for [ranked matches](api/app/category_matching.py) independent of the visible library page. PostgreSQL computes cosine similarities over stored vectors. Python combines those signals with text evidence and [applies the confidence rules](retrieval.md#how-category-matching-works). Reports are computed on demand. New uploads check just the new row for automatic filing. Category changes trigger a full scan with no automatic reassignment of the back catalog.

The editor distinguishes a confirmed category (`category_confirmed`) from a full review (`confirmed`). Both are protected. Bulk review locks the selected rows, rechecks each proposed pair and its prior label, and verifies that bulk choices are still strong. Stale choices return HTTP 409. Undo checks the expected state before restoring previous labels and review states.

### Managing categories

[Manage categories](web/src/ManageCategories.jsx) is a My library view. [Migration 4](api/app/database.py) gives every category a permanent UUID and enforces unique names ignoring case. Management actions use that ID plus the name the browser last saw. The searchable category columns still contain names. Foreign keys cascade a rename through screenshots, current feedback and previous labels in the same transaction. A changed name invalidates the profile vector, which can be regenerated after the rename. Old names are reserved for ordinary keyword search. The system category Unsorted stays outside this editor.

The [management service](api/app/category_management.py) counts filed and confirmed screenshots separately. Pending and strong counts come from the full matching report, so pending totals across categories can exceed the number of eligible screenshots. Archiving preserves existing labels, feedback and the browse filter. Matching and new assignments skip the archived category. Restoring an enabled category restarts the filing window at restoration.

1. **Preview.** Read both profiles, affected assignments, review states and feedback. Return counts, overlapping decisions and a fingerprint. Preview leaves the library unchanged.
2. **Confirm.** Serialize writes during the transaction, then recompute the fingerprint. Reject a changed preview with HTTP 409. Move assignments to the destination and retain its rules. An existing assignment overrides a conflicting dismissal. The destination wins other duplicate decisions. Retire the source with a reference to the destination and carry its names forward as aliases.
3. **Undo.** Keep one pre-merge snapshot and a fingerprint of the resulting state. Restore it only when the relevant state still matches. A new merge replaces this snapshot. Deleting a screenshot clears it so an undo cannot recreate its decisions.

The [database evaluation](api/eval/category_management.py) runs startup twice on a disposable library and checks duplicate names, archiving, conflict resolution, stale previews and safe Undo. It also checks that single uploads use the same thresholds as a full scan, a correction can change the rule, and discovery remembers a hidden group after another upload. See [test instructions](README.md#tests-and-build) and the [dated product evaluation](../product-evolution.md#product-evaluation).

### Drafting matching rules

A new name triggers a draft after a short pause. An existing category uses **Suggest with local AI** on demand. The [draft service](api/app/category_enrichment.py) reads up to five recently imported examples with confirmed category or reviewed status. It closes the database connection before sending the category fields, up to 90 title characters and 350 OCR characters per example, tags and any visual topics to local Ollama. The request excludes original files, filenames and personal note fields. The browser can display the example images using the normal authenticated image route.

The client restricts inference to a loopback endpoint, rejects cloud model configurations and disables redirects and proxy discovery. Responses pass a structured schema and keyword cleanup. If inference fails, a term appearing in at least two confirmed examples may be offered instead. Manual entry works independently. The owner selects text or keywords, edits them and saves. Only then do the normal category profile write and library scan run.

### Adapting confidence and discovering topics

[Confidence selection](api/app/category_confidence.py) recomputes each category’s rule using confirmed labels and explicit rejections. The matcher excludes the current screenshot from its example comparisons. A single-upload query includes the same historical choices as a full scan, then limits the returned matches to the new row. The UI shows the rule, sample size and replay counts in both Manage categories and Category suggestions. Undo, corrections and merges change the evidence used next time. There is no stored model state to reset. See [thresholds and trade-offs](retrieval.md#adaptive-confidence-thresholds).

[Category discovery](api/app/category_discovery.py) reuses the [topic graph](api/app/topics.py) grouping and repeat checks, with a lexical fallback for missing embeddings. The [Ideas view](web/src/CategoryIdeas.jsx) checks on library entry, changes and return to the tab. Only its optional naming step calls local Ollama. The call uses recurring terms and runs after the database connection closes. A model failure leaves the original proposals usable.

The browser sends the proposal fingerprint when hiding, restoring or creating a category. The server checks the latest membership, suggested fields, eligibility and visibility before applying the choice. A stale action returns HTTP 409. Creation and recording group membership share one transaction. Links use IDs, so renaming the new category leaves the discovery decision intact. Ordinary group scans perform no writes. Category creation leaves the back catalog untouched.

## Product decision history

The footer opens [Product evolution](web/src/ProductEvolution.jsx). The web build bundles the [illustrated chapters](web/src/EvolutionStory.jsx). A [read-only parser](api/app/evolution.py) loads the [versioned decision record](../product-evolution.md) at request time. The browser filters milestones by chapter, area and text. The timeline endpoint and Markdown download use only this record.

The signed-in page refreshes counts from `/api/analytics` every 15 seconds while visible. [Try it live](web/src/EvolutionLive.jsx) requests recent saves or search results on demand and looks up neighbors on the topic map. Ask uses the same chat endpoint and citation handling as the main app. Opening an original follows the owner's open history setting. A selected result or cited reply can open the [shared action editor](web/src/Actions.jsx). An explicit save creates a real action. The illustrated example and [presentation](../evolution/MindVault-evolution.pptx) contain no library data.

## Optional visual context

[Visual analysis](api/app/vision.py) checks that the configured Ollama endpoint is loopback and the installed Qwen3-VL model supports local image input. The client disables proxies and redirects. On macOS it uses a temporary preview with a 1536-pixel maximum edge. The model gets the image and extraction instructions without category names or prior answers. Plain text from the image remains untrusted. The API validates the structured response before storing it. No inference runs inside a database transaction.

For an opted-in batch, the browser uploads files first, then requests visual analysis in sequence for each new ID. Closing the tab can interrupt the visual pass. Opening the editor only fetches existing context. A user can retry or remove the context for an individual image. If analysis fails, the image, OCR and existing context remain available. Search checks descriptions, topics and possible titles plus a separate description embedding. The OCR and note embedding stays independent. Ask removes generated fields before choosing evidence. When no citation is available it can offer up to three possible images for inspection. See [visual ranking rules](retrieval.md#what-local-vision-adds).

## What persists

[Startup](api/app/database.py) initializes extensions before opening vector-aware connections. Existing goal feedback gains additional columns without replacing ratings or display dates. Restarting the server keeps these records in PostgreSQL.

| Record | Contents and scope |
|---|---|
| `screenshots`, `goals` | Original file reference, text, note, text embedding, optional visual context and visual embedding, category, review state, optional goal or project link, link date and the goal’s optional focus |
| `categories` | Permanent ID, name, origin, aliases, archive date, optional merge destination, description, keywords, optional local profile vector and automatic filing start time. A null start time disables automatic filing. |
| `category_merge_undo` | One snapshot of category metadata, assignment IDs and review states, feedback and the post-merge fingerprint. Excludes originals, OCR, notes and embeddings. |
| `screenshots.visual_context`, `screenshots.visual_embedding` | Removable JSON description, topics, possible titles and model tag, with a separate optional vector for categorization. |
| `category_feedback` | Latest decision per screenshot and category, with the previous state and batch ID for undoable actions. Deleting the screenshot removes its decisions. |
| `category_discovery_members` | Migration 5 stores a group fingerprint and linked screenshot IDs. The optional category ID distinguishes an approved group from a hidden one. Deleting a screenshot cascades to its membership. No OCR or model output is copied here. |
| `goal_recommendations` | One row per goal and screenshot. First and latest qualifying display, rating, snooze, Applied date, goal-context open count and latest open |
| `screenshot_activity` | One row per screenshot. Library-wide open count and latest open, plus daily briefing display dates, rating, Applied date and snooze |
| `daily_briefing_items` | Day, position, kind and references to the main screenshot, optional companion and goal. No copies of OCR or images |
| `learning_preferences` | One owner setting shared across devices. `remember_opens` starts enabled |
| `feedback_events` | Explicit goal and briefing actions, time, screenshot ID and optional goal ID. The UI resolves current titles and shows the last 20 events. The log remains until cleared or its source is deleted |
| `topic_feedback`, `insight_feedback` | Separate decisions to save or dismiss topic groups and pair connections |
| `knowledge_actions` | Migration 6 adds the approved text, type, origin, optional goal, question and answer snapshot, review date, status, completion and review times, outcome, optional result, learning choice and version. Each use has an independent UUID. |
| `action_sources` | Ordered action and screenshot links with optional original citation numbers. A database trigger removes the question and answer snapshot if a cited source is deleted. Cascades remove only the affected links. Owner-approved action text and results remain until the owner removes them. |

Deleting a screenshot cascades to its ratings, open counts, explicit activity events and primary daily picks. A removed companion leaves no valid pair to show. Original images stay outside the repository’s tracked code. A Git push does not back up the library, credentials or local database volume.

## API and UI contract

All paths below require owner sign-in. Writes also require an allowed origin. The [web application](web/src/App.jsx) uses relative URLs on both devices.

| Request | Effect |
|---|---|
| `GET /api/assets` or `GET /api/search` | Browse, search, restrict, sort and page. An exact goal filter tests the stored link. |
| `GET`, `POST` and `DELETE /api/assets/{asset_id}/vision` | Read, analyze or clear visual context. The upload client passes `on_upload=true` to check eligibility for automatic assignment. |
| `GET /api/categories`, `POST /api/categories` and `PUT /api/categories` | List names, create a profile or update its matching rules. Both writes return a whole-library report. |
| `GET /api/categories/manage` | Read active and archived profiles, counts and the latest eligible merge Undo. |
| `GET /api/categories/discovery` | Return recurring groups, proposed names, supporting terms, counts, sample references and hidden status. |
| `PUT /api/categories/discovery` | Validate the current proposal ID and perform `hide` or `restore`. To approve, send `discovery_id` with the edited fields to `POST /api/categories`. |
| `POST /api/categories/discovery/names` | Optionally refine visible names with local chat. Returns a map of accepted drafts and makes no database changes. |
| `POST /api/categories/{category_id}/manage` | Check `expected_name` and perform `rename`, `archive`, `restore`, `preview_merge` or `merge`. Confirmation requires the preview fingerprint. |
| `POST /api/categories/merges/{merge_id}/undo` | Check for subsequent changes and reverse the most recent eligible merge. |
| `POST /api/categories/suggest` | Return a draft description, keywords and example references without a write. |
| `GET /api/product-evolution` | Return the timeline and open decisions. Add `?download=true` for the source Markdown. |
| `GET /api/categories/matches` and `POST /api/categories/reanalyze` | Read suggestions or retry missing profile embeddings on local Ollama and rescan. |
| `POST /api/categories/review` and `POST /api/categories/review/{batch_id}/undo` | Accept or dismiss a match, assign strong matches in a batch or undo a review. |
| `POST /api/chat` and `GET /api/topics` | Return answers with evidence, a library search handoff, or the topic graph. |
| `GET /api/goals/{id}/recommendations` | Return the full related list, up to three suggestions, history, focus and thresholds. Fetching alone records no impressions. |
| `PUT /api/goals/{id}/intent` | Change or clear the optional focus. |
| `PUT /api/goals/{id}/recommendations/{asset_id}` | Save a goal choice, display, link or undo. A stale request to transfer or remove another goal’s link returns 409. |
| `GET /api/briefing` | Return today’s cards, up to three due reviews, the next Mac midnight and briefing feedback history. |
| `POST /api/actions/suggest` | Preview a local suggestion or template without saving. |
| `GET /api/actions` and `POST /api/actions` | List actions with their sources and due flags, or create a plan with validated sources. |
| `PUT /api/actions/{id}` | Revise title, details, type, goal and date on an open or awaiting-review action. |
| `POST /api/actions/{id}/state` | Apply one versioned change from `done`, `outcome`, `remind_later`, `cancel` and `reopen`. |
| `DELETE /api/actions/{id}?version=…` | Delete the action, result and source links. Preserve the library originals. |
| `PUT /api/briefing/{asset_id}` | Record a display or change the primary card’s feedback. |
| `POST /api/assets/{asset_id}/opened` | Count a successfully loaded original once per deliberate preview, with an optional goal context. Returns `recorded: false` when paused. |
| `GET /api/activity` and `PUT /api/activity` | Read preferences, total opens and recent actions. Apply `pause`, `resume`, `clear_opens` or `clear_log`. |
| `GET /api/analytics` | Return whole-library counts, category coverage and decisions, goal breakdowns, feedback summaries and Knowledge impact totals and groups. OCR, notes and written outcomes stay out of the report. |

## How to interpret the numbers

- **Shown** requires [40% of the card in an active tab for 700 ms](web/src/useCardVisibility.js). The server prevents repeated views from extending the same seven-day display cycle. A view of All related never starts this timer.
- **Opened** in [Analytics](web/src/LibraryAnalytics.jsx) counts distinct screenshots. [Activity](web/src/ActivityHistory.jsx) counts all deliberate opens. Pause prevents new counts. Clear removes counts and last-open dates from both scopes. Neither action removes ratings or the display timers.
- **Useful percentage** counts current Useful ratings among currently rated items with a recorded display. For example, if ten items appeared and two received Useful and one Off topic, the share is 2/3. An extra Useful vote in All related on an unseen item increases the total votes only. Each goal and screenshot pair counts once. Briefing feedback counts each screenshot once across dates.
- **Applied** counts distinct screenshots with at least one active quick Applied mark. This stays independent of Actions.
- **Knowledge impact** counts each action once, including repeated uses of a single screenshot. Done counts awaiting-review and completed actions. Reviewed counts current owner-reported outcomes only. A correction replaces the result for that action. Distinct screenshots used counts surviving sources of done actions. Goal, starting point, category and latest review month breakdowns exclude free text. Each category counts an action only once even if several of its sources share the category.
- **Recent feedback** is an action history. Undo changes the current choice and records the reversal. Clearing the log keeps the current choices. Removing a current choice requires its undo control.

## Release checks and limits

Run the [API tests, web build and quality checks](README.md#tests-and-build). With disposable data, compare All related with the exact goal filter, rate and undo a result, open an original twice, pause history, then restart. Check for the same daily picks, saved feedback and correct Analytics counts. Test both desktop and narrow layouts and verify real iPhone Safari separately.

The [recommendation evaluation](api/eval/recommendation_quality.py) uses invented examples with and without goal links. The [action evaluation](api/eval/action_workflow.py) uses a temporary local database and repeated initialization. Real relevance still needs the owner’s ratings. Pairwise map calculations can grow quadratically with library size. The current Actions page filters the full list on the client. Measure both before expanding beyond a personal library. Background notifications, cross-network sync and automated backups remain future work.
