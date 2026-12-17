# MindVault

MindVault helps you find a screenshot, check an answer against the original, and put the idea to use. Save a plan with its sources and come back later to record what happened. Your library stays on your Mac.

OCR extracts editable text on import. [Optional local vision](next/README.md#local-vision) reads the image itself and proposes a description, topics and possible titles. Library and Ask can now [find a screenshot by appearance](next/retrieval.md#how-hybrid-search-ranks-results). Try “architecture diagram with three interconnected services” after analyzing an image. Visual matches are labeled separately. For factual answers, Ask checks screenshot text, notes and linked goals or projects. [See what reaches the answer](next/api/tests/test_visual_retrieval.py).

## Project status

The **current MindVault app** is the React/Vite + FastAPI implementation under `next/`. Its local-network mode serves the built interface and API over HTTPS from the Mac and supports Safari on the same home Wi-Fi after one-time certificate trust and owner sign-in. PostgreSQL, screenshot files, OCR, embeddings, and model inference remain on the Mac. See [current app instructions](next/README.md).

**What can I use today?** Open [Today’s briefing](next/README.md#todays-briefing) on Home, rate any result in **All related**, and check [Analytics](next/README.md#library-analytics-and-history) for coverage, use and feedback. Notes, ratings and goal links are optional.

Choose **Use this idea** on a screenshot or **Use this answer** beneath a cited reply. [Actions](next/README.md#apply-and-track) keeps the sources with your task, decision, draft or experiment. Schedule a check-in on Home and record what happened. **Analytics → Knowledge impact** shows the results.

In **My library**, [manage categories](next/README.md#manage-categories), preview local AI suggestions for matching rules and [review existing screenshots](next/README.md#category-suggestions). Choose [Auto-file](next/README.md#auto-file) for any category to assign strong matches on future uploads. [Local vision](next/README.md#local-vision) can help categorize image-heavy screenshots alongside OCR.

Open [Ideas](next/README.md#category-ideas) to explore recurring subjects that could become new categories. Expand [Matching confidence](next/README.md#matching-confidence) under an active category to see how your decisions affect its thresholds. The [product evaluation](product-evolution.md#product-evaluation) covers category features, actions, outcomes and remaining checks.

**Why do search, goals and Ask show different results?** [How MindVault finds screenshots](next/retrieval.md) follows an FDE search through the library, explains [when filters apply](next/retrieval.md#when-filters-apply) and shows [how keyword and semantic rankings combine](next/retrieval.md#how-hybrid-search-ranks-results).

The earlier Python prototype in `app/` on port `8765` is **retired and stopped**. Its separate PostgreSQL 14.20 service is also stopped; its local data files remain under `.mindvault-local/` and were not deleted. Do not restart that prototype.

## Product evolution

[![How MindVault evolved from saving a recipe to trying it and recording the result](product-evolution.png)](product-evolution.md)

Follow a recipe through [seven illustrated chapters](product-evolution.md). See how the first Mac prototype grew to support iPhone Safari, cited answers, feedback, actions and outcome reviews. In the app footer, open **Product evolution** to explore the decisions behind each chapter. **Try it live** lets you follow your own screenshot through the same steps. [Decisions and gaps](decisions.md) summarizes the choices in effect today.

[Download the nine-slide PowerPoint](evolution/MindVault-evolution.pptx) · [Browse the illustrations](evolution/) · [See the capability map](mindvault-capabilities.png)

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
| 3. Challenge | Identify assumptions and conflicting claims across sources | On hold |
| 4. Connect and act | Turn saved knowledge into actions, follow up and record results. Link a goal or project if useful. | [Apply and Track](next/README.md#apply-and-track) are available, including optional local AI suggestions and outcome feedback. |
| 5. Proactive partner | Discover relevant screenshots, revisit older material and learn from feedback | [Goal suggestions](next/README.md#finding-suggestions-for-a-goal), the [topic map](next/README.md#exploring-topics-and-the-library-map), a daily in-app briefing and local analytics are available. Validate usefulness in daily use before adding notifications. |
| 6. iPhone and trusted sync | Native user-selected Photos capture, then design trusted sync and recovery | Later |

This is a learner's project: each build should leave a working app and teach one new capability. The Saturday target is intentionally smaller than the full vision and is not a production release.

## Current app architecture

The [architecture guide](next/architecture.md) maps the screens to their API routes, shows where feedback is stored and explains how both devices see the same daily selection.

```text
React/Vite web app  →  FastAPI JSON API  →  Python application services
                                            ├─ local OCR via Tesseract
                                            ├─ local Ollama embeddings, chat, category and action drafts (optional)
                                            ├─ local Qwen3-VL for selected screenshots (optional)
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
