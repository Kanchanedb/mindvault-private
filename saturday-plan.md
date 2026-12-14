# MindVault: Saturday first deliverable

**Target date:** Saturday, December 12, 2026  
**Build style:** hands-on vibe coding for the AI Builder workshop  
**Outcome:** one runnable local web app, not a production release or native iPhone app

**Implementation status (December 13, 2026).** The local app has regression tests, a versioned database migration for review status and metadata search, 24-item paging, and owner sign-in. Search, local model retrieval, and a relevance-gated connection were checked against the existing library. The owner reported that iPhone access works using the Mac's Wi-Fi IP address. My library now supports creating, linking, and filtering by goals and projects. See the [library guide](next/README.md#using-my-library).

## Product slice

MindVault helps a screenshot-heavy learner turn selected screenshots into personal memory they can search, question, and revisit. Keep the original visible, cite the items used in answers and suggestions, and let the user correct or dismiss AI output.

### Include

- Responsive web interface with three clear areas: Home, Library, and Ask MindVault.
- Import multiple user-selected screenshot files or a ZIP archive; retain originals and import metadata.
- Local OCR using Tesseract; allow text correction.
- Local category suggestions from OCR text, **Check category** and **Needs a category** review labels, editable tags, and delete controls.
- Category counts, sorting, search, and 24-item library batches for a larger screenshot collection.
- PostgreSQL keyword search plus vector retrieval over OCR text.
- Grounded Q&A with source screenshot and excerpt citations. Use local Ollama when configured; otherwise keep search and a retrieval-only fallback available.
- One “Today’s connection” suggestion supported by at least two saved items, with save/dismiss controls.
- Data remains available after restarting the app.

### Exclude

Native iOS capture, Photos library access, remote Pinecone, cloud inference, cloud accounts, public deployment, production encryption, backup/recovery, sync, notifications, billing, full knowledge graph, and autonomous external actions.

## Target architecture

```text
React + Vite (responsive web UI)
           │ same-origin local HTTPS/JSON
           ▼
FastAPI (API routes) ── Python services (ingest, retrieval, chat, insights)
           │                          ├─ local Tesseract OCR
           │                          └─ optional local Ollama
           ▼
PostgreSQL 17 on the Mac
  ├─ vector extension: vector columns / embedding compatibility
  ├─ pg_pinecone: local native vector search
  └─ PostgreSQL full-text search

Original screenshot files → local app storage on the Mac
```

Install both PostgreSQL extensions. Use pgvector-compatible vector columns and create a pg_pinecone native index for the prototype's vector-search learning slice. Do not configure the remote Pinecone engine. Use PostgreSQL full-text search locally for keyword retrieval. `pg_pinecone`'s current official setup calls for PostgreSQL 17 or 18 with pgvector installed ([requirements and quickstart](https://pgxn.org/dist/pg_pinecone/)).

Keep model calls and OCR local. If Ollama is not installed or the model is unavailable, import, OCR, and keyword search must still work. Do not silently fall back to a hosted model.

## Schedule and build order

### Thursday, December 10 — foundation and persistence

1. Freeze this scope and retain the current Layer 1 app as a known starting point.
2. Stand up the PostgreSQL 17 image with `vector` and `pg_pinecone`; verify the extensions can be created and the native engine can index a small vector table.
3. Create the React/Vite shell and FastAPI app; separate API routes from reusable services.
4. Port the screenshot import flow and keep OCR local; persist original, metadata, and text.

### Friday, December 11 — usable library and retrieval

1. Build Home, Library, upload, local category/tag suggestions, OCR correction, and category editing.
2. Add PostgreSQL full-text search.
3. Add local embeddings and pg_pinecone native vector search.
4. Add chat retrieval, citations to source screenshot and matching text, and a no-Ollama fallback.

### Saturday, December 12 — evidence-backed insight and demo

1. Add a single connection suggestion based on multiple saved items; show evidence and save/dismiss controls.
2. Polish responsive layout and loading, empty, and failure states.
3. Walk the complete demo with at least 10 non-sensitive selected screenshots: import → review → search → ask → inspect citations → dismiss/save a connection → restart and confirm persistence.
4. Deliver a short run guide and a list of known shortcuts/risks.

## Acceptance checklist

- [ ] Starts locally on the Mac from a documented command.
- [ ] PostgreSQL 17 has both `vector` and `pg_pinecone` installed; local native search is used, with no Pinecone account or remote engine.
- [ ] At least 10 selected screenshots can be imported; originals and records survive an app restart.
- [ ] ZIP import ignores non-images, limits archive size and image count, and never extracts archive paths onto disk.
- [ ] Clear categories are assigned from OCR locally; uncertain items are marked for review, and user edits are preserved.
- [ ] Tag suggestions can be accepted or edited; category counts, sorting, search, and 24-item batches work in the library.
- [ ] OCR is local, visible, and correctable.
- [ ] Keyword and vector searches show matching original screenshots and evidence text.
- [ ] Q&A cites its sources, says when the library lacks evidence, and works without a hosted AI provider.
- [ ] The one proactive suggestion is grounded in saved items and can be dismissed or saved.
- [ ] Current data is stored on the Mac; prototype limitations are visible in the run guide.

## Local-first boundary

The Saturday app is a single-user Mac-hosted prototype. The browser UI and API talk to local processes; screenshot bytes, OCR text, and embeddings stay on the Mac. Local storage is not automatically encrypted. The current prototype is not production-secure.

The responsive web app can be opened in Safari on the same home Wi-Fi using the Mac's local HTTPS service after certificate trust and owner sign-in. A future SwiftUI iPhone app still needs trusted transport, device-local storage, sync, conflict handling, encryption, recovery, and deletion design.

## Learning checkpoints

- Explain the browser → API → service → database flow.
- Explain how OCR text becomes a vector and how pgvector-compatible columns work with pg_pinecone.
- Compare full-text and vector retrieval on the same saved item.
- Inspect why each screenshot was cited for a generated answer or connection.
- Record one failure and the next small experiment rather than hiding uncertainty.
