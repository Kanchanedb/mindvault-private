# MindVault

MindVault turns screenshots a person chose to keep into personal memory they can find, question, connect, and use. Saving an image is a signal of interest, not proof of belief or endorsement. The long-term product is a thinking partner and execution aid; the first builds should prove value in small steps.

## Project status

The **current MindVault app** is the React/Vite + FastAPI implementation under `next/`. Its local-network mode serves the built interface and API over HTTPS from the Mac and supports Safari on the same home Wi-Fi after one-time certificate trust and owner sign-in. PostgreSQL, screenshot files, OCR, embeddings, and model inference remain on the Mac. See [current app instructions](next/README.md).

**What can I use today?** Open [Today’s briefing](next/README.md#todays-briefing) on Home, rate any result in **All related**, and check [Analytics](next/README.md#library-analytics-and-history) for coverage, use and feedback. Notes, ratings and goal links are optional.

**Why do search, goals and Ask show different results?** [How MindVault finds screenshots](next/retrieval.md) follows an FDE search through the library, explains [when filters apply](next/retrieval.md#when-filters-apply) and shows [how keyword and semantic rankings combine](next/retrieval.md#how-hybrid-search-ranks-results).

The earlier Python prototype in `app/` on port `8765` is **retired and stopped**. Its separate PostgreSQL 14.20 service is also stopped; its local data files remain under `.mindvault-local/` and were not deleted. Do not restart that prototype.

## Product evolution

[![How MindVault evolved, from a saved screenshot to an answer you can check](product-evolution.png)](product-evolution.md)

Follow a saved recipe through [five illustrated chapters](product-evolution.md), from the first Mac prototype to answers you can check against the original. In the app footer, open **Product evolution** and choose **Try it live** to follow a screenshot from your own library. Each chapter links to the decisions behind it. [Decisions and gaps](decisions.md) summarizes the choices in effect today.

[Download the seven-slide PowerPoint](evolution/MindVault-evolution.pptx) · [Browse the illustrations](evolution/)

## Product decisions

- **Platforms:** web and mobile. Build the web experience first; native iPhone capture follows.
- **Input:** screenshots the user selects, not all photos or general browsing history.
- **Agent:** proactive, with a reason and evidence; user can save or dismiss suggestions. No autonomous external actions.
- **Privacy:** local-first. Files, OCR, database, embeddings, and model inference stay on the user's Mac. Do not send personal content to hosted AI. iPhone access is limited to the home network and requires local HTTPS plus owner sign-in.
- **Business model:** explore after repeat value is demonstrated.

## Roadmap

| Layer | Product capability | Status |
|---|---|---|
| 1. Capture and remember | Import selected images or ZIP archives, preserve originals, review OCR and local category suggestions, tag, delete, and search | Current app |
| 2. Ask and understand | Search by meaning, ask questions, see cited screenshots and excerpts | Current app |
| 3. Think and challenge | Surface assumptions and tensions; let the user correct, reject, or annotate | Later |
| 4. Connect and act | Link screenshots to a goal or project and find them together in [My library](next/README.md#using-my-library) | Manual links and filters are available. Turning a saved insight into an action is planned. |
| 5. Proactive partner | Discover relevant screenshots, revisit older material and learn from feedback | [Goal suggestions](next/README.md#finding-suggestions-for-a-goal), the [topic map](next/README.md#exploring-topics-and-the-library-map), a daily in-app briefing and local analytics are available. Validate usefulness in daily use before adding notifications. |
| 6. iPhone and trusted sync | Native user-selected Photos capture, then design trusted sync and recovery | Later |

This is a learner's project: each build should leave a working app and teach one new capability. The Saturday target is intentionally smaller than the full vision and is not a production release.

## Current app architecture

The [architecture guide](next/architecture.md) maps the screens to their API routes, shows where feedback is stored and explains how both devices see the same daily selection.

```text
React/Vite web app  →  FastAPI JSON API  →  Python application services
                                            ├─ local OCR via Tesseract
                                            ├─ local Ollama embeddings/chat (optional)
                                            ├─ product-evolution.md for the decision timeline
                                            └─ PostgreSQL 17
                                               ├─ pgvector vector columns
                                               ├─ pg_pinecone native search engine
                                               └─ PostgreSQL full-text search
Local screenshot files remain on the Mac.
```

Use PostgreSQL 17 with both `vector` and `pg_pinecone` installed. Store vectors in pgvector-compatible columns and use pg_pinecone's native engine locally; do not configure its remote Pinecone engine. Use PostgreSQL full-text search for keyword retrieval. The native pg_pinecone engine runs within PostgreSQL without a Pinecone account or network calls, and can index existing pgvector columns ([pg_pinecone documentation](https://pgxn.org/dist/pg_pinecone/)).

The local-network API is a single-Mac personal setup, not a sync service or production security boundary. PostgreSQL stays loopback-only. Do not set up router port forwarding or public deployment.

## Open the current app

Follow [next/README.md](next/README.md) to configure the owner password, create a local HTTPS certificate, trust it on your devices, and start the app. The `app/` folder is retained only as a marked legacy reference; its start script is disabled.

## Prototype boundaries

- No cloud accounts, internet deployment, cross-device sync, production encryption, backups, notifications, billing, or autonomous actions. A local owner sign-in protects access to the Mac-hosted library.
- Local storage does not automatically mean encrypted storage. Do not use sensitive screenshots in the prototype.
- OCR and model suggestions can be wrong. Preserve originals and show evidence; allow correction and dismissal.
- Keep “saved,” “user-confirmed,” and “model-inferred” information distinct.
- Business model remains open until repeat value is demonstrated.

See [decisions and gaps](decisions.md) for rationale and deferred choices. Files in `sources/` are read-only reference material.
