# MindVault local app

The React/Vite + FastAPI application in this folder is the current MindVault app. The old Python prototype in `../app/` is retired; do not start it.

For a walkthrough of search and recommendations, read [How MindVault finds screenshots](retrieval.md). Start with [one topic, three result counts](retrieval.md#one-topic-three-result-counts) or [troubleshoot a missing screenshot](retrieval.md#when-a-screenshot-seems-to-be-missing).

See the [architecture and data flow](architecture.md) for local processing, API routes, storage and restart behavior.

## What stays local

- Screenshot originals, OCR, PostgreSQL metadata, embeddings, and Ollama inference stay on the Mac.
- Feedback, reminder dates and original-open counts stay in the same local database. Open counting starts enabled. **Analytics → Activity on this Mac** lets you pause it or clear its history.
- PostgreSQL 17 and its `vector` and `pg_pinecone` extensions listen on `127.0.0.1:55432` only.
- The owner password hash, signed-session key, and local TLS certificate authority are stored under `.mindvault-next/` with owner-only file permissions.
- Safari access is limited to the Mac's Wi-Fi address and requires HTTPS and owner sign-in. This setup is for the same home Wi-Fi only. Do not configure router port forwarding or public deployment.

## First-time setup

Prerequisites: macOS, Docker Desktop, Node.js, Python 3.11+, OpenSSL, Tesseract, and optionally Ollama.

1. From `next/`, start PostgreSQL: `docker compose up -d db`.
2. From `next/api/`, create and activate `.venv`, then install `requirements.txt` if needed.
3. From `next/web/`, run `npm install` if needed, then `npm run build`. FastAPI serves the built interface and API from one HTTPS origin.
4. Configure the local owner password: from `next/api/`, run `.venv/bin/python -m app.auth_cli set-password`. Use at least 14 characters. To change it later, rerun the command; this invalidates existing sessions.
5. From the project root, run `bash next/scripts/prepare-iphone-https.sh`. It creates a local CA and Mac server certificate, derives the Mac's Bonjour name and Wi-Fi address, and writes local host settings to ignored file `next/.env.local-network`.
6. Trust the generated `.mindvault-next/certs/mindvault-local-ca.cer` on the Mac and iPhone. AirDrop the certificate to iPhone, install the downloaded profile, then enable full trust in **Settings → General → About → Certificate Trust Settings**. In macOS Keychain Access, add the same certificate to the login keychain and set it to Always Trust. Never share the CA private key.
7. Run `bash next/scripts/run-local-network.sh` from the project root. On either device, open `https://<Mac Bonjour name>.local:8443` and sign in. If the name does not resolve on iPhone, open the `https://<Mac Wi-Fi IP>:8443` address printed in the terminal. The certificate covers both addresses.

Reserve the Mac's Wi-Fi address in the router if available. If its Wi-Fi address changes, rerun the certificate setup script. The local-network script binds only to the detected Wi-Fi interface address; if macOS asks about network access, allow MindVault on the private home network only.

## Using My library

Use **Category** for the subject of a screenshot and **Goal or project** for what you want to use it for. For example, a screenshot in *Learning & Ideas* can also belong to a *Leadership workshop* project.

1. In **My library**, choose **Add goal** or **Add project** and give it a name. A new goal or project starts with zero linked screenshots.
2. Open **Review screenshot** (or **Edit details** on a reviewed item). Under **Link to a goal or project**, select an existing entry or create one, then choose **Save & mark reviewed**. Each screenshot can have one such link. When adding multiple screenshots or a ZIP, you can choose a link once for the batch.
3. Choose the name in the **Goal or project** filter to see **Linked only**. The number beside the name counts the screenshots you filed there. **Category** and search can narrow the results further. **Clear filter** removes the goal or project restriction.
4. Choose **Search all related** to clear the goal and category filters and search across the library. You can also type a goal or project name in the search box. For example, `FDE`, `Forward Deployed Engineer` and `FDE leadership` find the same topic when FDE leadership is the only goal with those initials. You can search for FDE even if you have no goals.

With a search term, MindVault chooses [topic discovery](retrieval.md#how-topic-discovery-works) or [hybrid search](retrieval.md#how-hybrid-search-ranks-results) across the library. It then applies any selected category and goal restrictions together, sorts the matches and returns 24 per page. With an empty search box, the database filters the saved records directly. See [when filters apply](retrieval.md#when-filters-apply).

| Review label | What to do |
|---|---|
| **Check category** | Local keyword rules suggested a category from the extracted text. Open the screenshot and keep or change the suggestion. |
| **Needs a category** | No rule matched. Pick a category if useful, or leave the screenshot **Unsorted**. |
| **Reviewed by you** | You saved the review editor. Saving marks the screenshot reviewed even if you made no edits. Use **Edit details** to revisit it. |

On **Home** and in an empty **Ask your library** conversation, the orange starburst and blue rings are the MindVault logo. In a conversation, **You** labels your question and **MindVault** labels the reply.

## Today’s briefing

Open **Home** to see up to three picks for the Mac’s calendar day. **Worth revisiting** can bring back something idle for a week. **For a goal** looks for a match to a goal, focus or linked example. **Possible connection** shows two related originals to compare. A library without goals can still get reminders and connections. A new library can have an empty briefing.

Tap a title or image to inspect the original. **Useful** helps future picks. **Off topic** and **Applied** retire that screenshot from the briefing until undone. **Snooze 7 days** pauses it. These actions apply to the main screenshot of a pair. Use **Undo** or **Briefing feedback and snoozes** to reverse a choice.

The Mac picks the cards when you visit Home. Returning that day reuses the picks, including from Safari on the same Wi-Fi. An open page checks again at midnight or when you return to the tab. Delivery is in the app only. [See how the briefing works](retrieval.md#how-the-daily-briefing-works).

## Finding suggestions for a goal

On **Home → For your goal**, choose an existing goal or project. Your browser remembers the selection. Open a screenshot to check the original. A linked source under a result opens the screenshot that explains the match.

**All related** checks the full library and lists every qualifying match, including repeated captures, screenshots filed elsewhere and items without notes or links. **How these matches were found** shows the counts and local similarity rules. Browsing starts no reminder timers and makes no changes to your links.

- **Direct** includes manual links and occurrences in screenshot text, title, note, tags, filename or category. A direct match works even when an embedding is missing.
- **Related** checks local text similarity and shared terms. For example, a similarity of at least 0.57 to a direct example plus two distinct terms in a single passage can qualify. Very strong semantic matches can use different words. OCR mentions provide examples even when nobody has organized the screenshots.
- **Connected** follows a limited number of additional links in the library map. A map link starts at 0.62. Group expansion requires two distinct originals with independent evidence for a shared source term. Each additional group member needs a strong link (0.68) or support from both examples, including at least one map link. Duplicate captures count once as evidence. Similarity compares saved text and is not a probability of relevance.

**Suggestions** separately ranks up to three distinct items. **Add a focus** lets you describe the result you want in one sentence, such as “Find better discovery questions for my next customer call.” Use **Edit focus** to change it or save an empty field to clear it. The focus, ratings and timing apply to this shortlist. Saved vectors and words can still support matches while the local embedding service is unavailable. See [how suggestions change over time](retrieval.md#how-suggestions-change-over-time).

You can give feedback on **every All related result**, on **Suggestions** and in **My library** when a topic search identifies a single goal or project. Check the **For …** label before rating. For example, choose FDE leadership and mark a result **Off topic**. It stays in All related and can still be useful to another goal.

- **Link to goal** or **Link to project** files an unassigned screenshot under your selection. My library shows exactly the links you made. Suggestions skip screenshots already assigned elsewhere. You can rate those results without moving them.
- **Useful** gives similar relevant material a small ranking boost. **Off topic** hides the item from suggestions and lowers the rank of close matches for that goal. You can undo a choice immediately or through **Your feedback and snoozes**.
- **Snooze 7 days** pauses the suggestion for a week. Timing and ratings are independent. Both live on your Mac and apply on either device when you select the same goal and refresh Home.
- **Mark applied** records that you used this idea for the goal. It stops reminders for that goal until undone and helps similar ideas. Select the marked action again to remove it.
- **Your feedback and snoozes** lists current choices and repeated opens for this goal. Open the original, reverse a choice or clear its goal-specific open count here. The app can explain which earlier example changed a suggestion’s rank.

A suggestion counts as shown when it stays visible briefly. You can return to it during the first 24 hours. After that, it rests until seven days after its first appearance in that cycle. One slot can bring back an earlier suggestion or a screenshot linked at least a week ago. MindVault uses the import date for older links with unknown link dates. Reappearing items are labeled **Worth revisiting**.

## Library analytics and history

Open **Analytics** from the sidebar or the bottom navigation. The report covers the entire library. Select a category or goal to browse its filed screenshots. Use **Search all related** from a goal filter to include other relevant material.

- **Library coverage** shows readable text, semantic indexing, reviewed screenshots and optional links and notes. A screenshot may lack both a note and a goal.
- **Opened** counts distinct screenshots whose full-size original you opened. **Activity on this Mac** counts all such opens, including repeats. A thumbnail never adds an open.
- **Marked applied** counts each screenshot once across all goals and briefings. It records what you marked as used. MindVault does not infer whether the result was successful.
- **Recommendation feedback** separates goal suggestions and the daily briefing. Totals include ratings from All related. The percentage is Useful divided by Useful plus Off topic among shown, rated items only. With no such ratings the app shows a message instead of a percentage.
- **Pause open history** stops counting new opens across both devices. Existing counts still influence rankings until you choose **Clear opens**. Ratings, links, snoozes and visibility timers remain active. **Recent feedback** shows the latest 20 actions. **Clear feedback log** erases the event history while keeping current choices. To remove a rating, undo it in Home.

## Exploring topics and the library map

**Home → Topics worth revisiting** starts with the top five groups of related screenshots. Choose **Show all … topics** to see the remaining groups with distinct examples. Select the section heading to collapse or expand the whole list. Your browser remembers that choice the next time you open Home. Expand an individual topic to see all its distinct examples. **Versions** opens other captures of the same material. Repeated captures count toward the screenshot total but occupy one highlight. **Save topic** records your choice on the Mac. **Dismiss** removes that suggestion from Home. Both remain available in the map.

**My library → Map** includes screenshots across the entire library. Select a topic to focus its group or choose a screenshot to see its excerpt and up to five closest matches. Select **Open original screenshot** to inspect the evidence. Use **List** for search, category and goal filters, editing, and sorting.

The map uses locally stored text embeddings. Raise **Minimum similarity** above 0.62 to narrow the selected screenshot’s neighbor list to stronger matches. Positions are approximate and stay stable as you change the cutoff. A line marks an actual match meeting the cutoff. Screenshots without an embedding still have a dot and can be opened.

## Asking your library

To browse, try **Show me all screenshots related to FDE**. Ask returns the match count and a button to view the full search in My library. Inferred connections are kept separate from citations. See [how Ask chooses evidence](retrieval.md#how-ask-chooses-evidence) for examples of each question type.

For a factual question, Ask searches for up to five relevant screenshots using both words and meaning. It selects passages from across their OCR, and local Ollama picks short answers that MindVault can trace to the saved wording. Each source card shows the supporting passage and opens the original. Personal notes and goal links keep their own labels. A question about why you saved a clearly identified screenshot can be answered directly from your note.

A question about a specific fact, such as the cooking time for one dish, gets an additional check against the source. If the saved material does not answer the question, Ask can say so. If local chat is unavailable, a clearly labeled matching passage may still be shown. Broad lists describe the retrieved material and can miss items elsewhere in the library.

For **What themes appear across my library?**, Ask compares the whole indexed library through the topic map. It describes up to three recurring groups, ranked by distinct screenshots, and cites two original screenshots for each. Repeat captures count once. Local Ollama can explain how the examples relate; Ask checks that interpretation against both excerpts and can use the map description when the check fails or the model is offline. The answer reports indexing coverage and explains when there is too little evidence for a recurring theme.

## Product evolution

Choose **Product evolution** in the footer. The overview and five illustrated chapters follow one fictional rice recipe. Choose **Enlarge** to present a chapter and use the arrow keys to move between illustrations. **Save image** downloads the current PNG.

**Try it live** uses your signed-in library. Counts refresh every 15 seconds while the page is visible. In **Search**, enter a phrase or choose **Show recent**. Select a result to compare the original with the extracted text and explore nearby screenshots on the topic map. A category limits the search results. The map and **Ask** use the whole library. To check a factual reply, open a cited passage.

Each chapter links to its part of **Decision history**. Search for *iPhone*, *OCR* or *category*, filter by area and expand **Why this changed** to see the original problem, trade-off and evidence. **Download Markdown** saves the [product record](../product-evolution.md) with relative links to the illustrations, evidence and [category feature evaluation](../product-evolution.md#product-evaluation). Personal search results and answers stay out of the download.

## Local development

After editing the web UI or icons, run `npm run build` from `next/web/` and reload Safari on the Mac or iPhone. The HTTPS app serves the files from `next/web/dist/`.

For UI iteration, run Vite from `next/web/` with `npm run dev`. After the local HTTPS setup has created `next/.env.local-network`, Vite reads the Mac's LAN address and proxies API calls to the same FastAPI process on port `8443` that serves Safari and iPhone. Start it with `bash next/scripts/run-local-network.sh` from the project root. This keeps both interfaces on one API process; restarting that script updates both.

If the local HTTPS setup has not been completed, Vite falls back to `http://127.0.0.1:8000`; in that mode, start FastAPI from `next/api/` with `.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000`. Do not run both API modes as separate development backends. After changing API code, restart the API process that Vite is currently proxying to. For the configured HTTPS mode, this is the process on port `8443`.

## Tests and build

- API tests: from `next/api/`, `.venv/bin/python -m unittest discover -s tests -v`.
- Web production build: from `next/web/`, `npm run build`.
- Ask quality check: [the evaluation script](api/eval/ask_quality.py) includes setup instructions for running authored answer and citation cases against local Ollama and a disposable PostgreSQL database.
- [Theme evaluation](api/eval/theme_quality.py) checks whole-library coverage, citation pairs, and libraries with too little distinct evidence.
- From `next/api/`, run `.venv/bin/python -m eval.recommendation_quality` to compare rankings before and after feedback on six synthetic cases across FDE, gardening and AI engineering. Add `--local-model` to regenerate similarities with local Ollama. These [authored scenarios](api/eval/recommendation_quality.py) are separate from your library and its actual feedback.

## Data and recovery boundaries

This is a single-user learning prototype. Local files and the PostgreSQL volume are not encrypted by this app. There is no backup/recovery workflow, sync, remote access, native iPhone capture, or production security review. Back up the Mac and database volume using a method you trust before treating this as the only copy of important material.

The earlier Layer 1 import script remains available at `api/import_legacy.py`. Run it only after backing up the local database and originals.
