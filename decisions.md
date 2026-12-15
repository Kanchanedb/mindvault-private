# MindVault decisions and gaps

This page summarizes the current choices. The [product evolution timeline](product-evolution.md) records why they changed, the trade-offs, supporting evidence and unresolved decisions. [Add the next milestone](product-evolution.md#adding-the-next-milestone) there when a decision changes the product.

## Product choices

| Area | Decision | Rationale |
|---|---|---|
| Product | Personal memory, thinking partner, and eventual execution support | Preserves the full vision without making the first build do everything |
| Input | User-selected screenshots only | Avoids broad access to photos and unrelated images |
| Platforms | Responsive web first; native iPhone app later | Get a complete learning slice working before adding OS integration |
| Agency | Proactive suggestions are evidence-backed, optional, and dismissible | A saved item can prompt a suggestion but should not trigger actions |
| Privacy | Local processing and storage for this prototype | No screenshot or OCR content goes to hosted AI by default |
| Screenshot categories | Apply local OCR-text rules when a category is clear; mark uncertain items for review and offer editable tag suggestions | Organizes a growing library without sending private screenshot text to a hosted model |
| Product history | Use [one versioned Markdown file](product-evolution.md) for the repository and the in-app timeline. Keep dated pilots, owner reports and future decisions distinguishable. | A reader can reconstruct the product’s direction without accessing private library records. |
| Goals and projects | The owner can link each screenshot to one goal or project and filter the library by that link alongside its category | The category describes the subject. The optional link records the owner's intended use. |
| Topic discovery | Search the whole library for related material, including screenshots without notes or links. Keep the My library goal filter limited to saved links. | People can discover a useful connection while retaining control over how they file screenshots. |
| Recommendations | Apply focus, ratings, snoozes and timing to Suggestions. Keep All related available independently. | Pausing a reminder should leave its source discoverable. |
| Resurface | Choose up to three cards on the Mac when Home opens. Pin the selection for that calendar day. | The owner can return from another device, even without creating a goal. No background scheduler is needed. |
| Learn | Accept reversible ratings and Applied marks on the full related list and goal Suggestions. Keep daily feedback separate. Allow local open counting to be paused or cleared. | Explicit judgments should carry more weight than opening a screenshot twice. |
| Measure | Use local coverage and feedback counts. Calculate usefulness only among items both shown and rated. | A small sample, an unrated impression or an Applied mark alone cannot establish an outcome. |
| Business model | Unresolved | Validate repeat value first |

## Current architecture decisions

| Layer | Decision |
|---|---|
| Web UI | React + Vite, responsive desktop/mobile browser interface |
| API | FastAPI serves the built UI and same-origin JSON API; local-network mode uses HTTPS and owner sign-in |
| Access | Safari on the same home Wi-Fi; locally generated certificate trusted on Mac/iPhone; no router forwarding |
| Database | PostgreSQL 17 on the Mac, exposed only on loopback |
| Vector storage | pgvector `vector` columns; use the embedding model's actual dimension |
| Vector index/search | Install pg_pinecone and use its local `native` engine; retain pgvector-compatible columns and SQL |
| Keyword search | PostgreSQL full-text search |
| Retrieval | Ordinary searches and factual questions combine keyword and semantic ranks. Recognized topics use direct matches and supported connections. Apply selected List filters before paging. See the [retrieval guide](next/retrieval.md). |
| Personalization | Use the [local activity and feedback tables](next/architecture.md#what-persists) in PostgreSQL. Adjust eligible suggestions using similar examples. Keep model weights unchanged. |
| OCR | Tesseract locally in the new API; the current Layer 1 app retains its Apple Vision fallback |
| Embeddings and chat | Optional local Ollama; if unavailable, keep import and keyword search usable and show a clear chat fallback |
| Image files | Original screenshots in local app storage, with PostgreSQL metadata and OCR text |
| Remote Pinecone | Not enabled; no Pinecone account or remote vector index in this build |

`pg_pinecone` is a PostgreSQL extension that works with pgvector columns; it is not the hosted Pinecone database itself. Its native engine runs inside PostgreSQL; its separate `remote` engine uses Pinecone's managed service. This project chooses the native engine for local processing. See [pg_pinecone's official PGXN release page](https://pgxn.org/dist/pg_pinecone/).

The older Python standard-library app is retired. The React + FastAPI app in `next/` is current and uses a separate PostgreSQL 17 database. Open **Analytics** for current counts. The [architecture guide](next/architecture.md) describes the active system.

## Layer 1 completion criteria

- Import supported screenshots individually or from a ZIP archive.
- Keep local originals and OCR text; auto-assign clear categories locally, mark uncertain items for review, and let the user edit categories, tags, and text.
- Search filenames, OCR text, categories, and tags; show category counts, sorting, and paged results for larger libraries.
- Delete a screenshot from the library and remove its local original.
- Keep all storage and processing on the Mac.

## Saturday acceptance criteria

1. Run the web app and PostgreSQL locally on the Mac.
2. Import at least 10 selected screenshots and preserve the original images.
3. Extract text locally, show it beside the original, and let the user correct it.
4. Review local category/tag suggestions, edit them, and delete screenshots from the library.
5. Search by keyword and vector similarity; return the original screenshot and matching excerpt.
6. Ask a question; when local Ollama is configured, answer from retrieved screenshot excerpts and cite each source. When it is unavailable, show a useful retrieval-only fallback.
7. Show one proactive connection grounded in at least two saved items, with save/dismiss controls. No notifications or external actions.
8. Restart the app and confirm imported records remain available.

## Privacy and safety boundary

- This is a local, single-user learning prototype, not production security.
- Do not use hosted OCR or model APIs with personal screenshot content. Use local OCR and optional local Ollama.
- The app is a responsive web app, not a native iPhone app. Local-network mode allows Safari on the same Wi-Fi after manual certificate trust and owner sign-in; screenshot data and models remain on the Mac.
- No cloud accounts, public access, encryption-at-rest claim, backups, sync, deletion guarantees, production upload hardening, notifications, or payments.
- Preserve the original image and show the OCR evidence. OCR, generated categories, answers, and connections can be wrong.
- Distinguish “saved,” “user-confirmed,” and “model-inferred.” A save is not proof of the user's belief or endorsement.
- A suggestion that is saved as an action is not proof that the suggestion caused an outcome.

## Gaps to revisit after the first deliverable

1. The owner reported iPhone access using the Mac's Wi-Fi IP address. Confirm Bonjour name resolution and verify the home-network access boundary.
2. Design encryption, identity, key recovery, backup, deletion, offline use, and conflict handling before adding remote access or sync.
3. Decide whether to use local models on iPhone, the Mac, or both; test latency and battery/storage needs.
4. Review local OCR and retrieval quality with a representative set of screenshots.
5. Compare [authored recommendation cases](next/api/eval/recommendation_quality.py) with actual ratings in Analytics. Review false positives, neglected topics and repeat reminders before adding scheduled delivery or notifications. Applied records personal use. A future outcome feature would need to capture what happened afterward.
6. Explore business model only after repeated user value is observed.

The project's `sources/` folder is reference-only and currently contains no screenshots. Any claims drawn from unavailable screenshots remain provisional until those references are supplied and reviewed.
