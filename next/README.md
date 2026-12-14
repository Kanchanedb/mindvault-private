# MindVault local app

The React/Vite + FastAPI application in this folder is the current MindVault app. The old Python prototype in `../app/` is retired; do not start it.

## What stays local

- Screenshot originals, OCR, PostgreSQL metadata, embeddings, and Ollama inference stay on the Mac.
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
3. Choose the name in the **Goal or project** filter to see its linked screenshots. The number beside the name is its total across the library. **Category** and search can narrow the results further. **Clear filter** removes the goal or project restriction.

| Review label | What to do |
|---|---|
| **Check category** | Local keyword rules suggested a category from the extracted text. Open the screenshot and keep or change the suggestion. |
| **Needs a category** | No rule matched. Pick a category if useful, or leave the screenshot **Unsorted**. |
| **Reviewed by you** | You saved the review editor. Saving marks the screenshot reviewed even if you made no edits. Use **Edit details** to revisit it. |

On **Home** and in an empty **Ask your library** conversation, the orange starburst and blue rings are the MindVault logo. In a conversation, **You** labels your question and **MindVault** labels the reply.

## Exploring topics and the library map

**Home → Topics worth revisiting** shows up to five groups of related screenshots. Expand a topic to see up to five distinct examples. When captures are semantically similar and share much of the same extracted text, **versions** lets you open each original. Repeated captures count toward the screenshot total but occupy one highlight. **Save topic** records your choice on the Mac. **Dismiss** removes that suggestion from Home. Both remain available in the map.

**My library → Map** includes screenshots across the entire library. Select a topic to focus its group or choose a screenshot to see its excerpt and up to five closest matches. Select **Open original screenshot** to inspect the evidence. Use **List** for search, category and goal filters, editing, and sorting.

The map uses locally stored text embeddings. Raise **Minimum similarity** above 0.62 to narrow the selected screenshot’s neighbor list to stronger matches. Positions are approximate and stay stable as you change the cutoff. A line marks an actual match meeting the cutoff. Screenshots without an embedding still have a dot and can be opened.

## Local development

After editing the web UI or icons, run `npm run build` from `next/web/` and reload Safari on the Mac or iPhone. The HTTPS app serves the files from `next/web/dist/`.

For UI iteration, run Vite from `next/web/` with `npm run dev`. After the local HTTPS setup has created `next/.env.local-network`, Vite reads the Mac's LAN address and proxies API calls to the same FastAPI process on port `8443` that serves Safari and iPhone. Start it with `bash next/scripts/run-local-network.sh` from the project root. This keeps both interfaces on one API process; restarting that script updates both.

If the local HTTPS setup has not been completed, Vite falls back to `http://127.0.0.1:8000`; in that mode, start FastAPI from `next/api/` with `.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000`. Do not run both API modes as separate development backends. After changing API code, restart the API process that Vite is currently proxying to. For the configured HTTPS mode, this is the process on port `8443`.

## Tests and build

- API tests: from `next/api/`, `.venv/bin/python -m unittest discover -s tests -v`.
- Web production build: from `next/web/`, `npm run build`.

## Data and recovery boundaries

This is a single-user learning prototype. Local files and the PostgreSQL volume are not encrypted by this app. There is no backup/recovery workflow, sync, remote access, native iPhone capture, or production security review. Back up the Mac and database volume using a method you trust before treating this as the only copy of important material.

The earlier Layer 1 import script remains available at `api/import_legacy.py`. Run it only after backing up the local database and originals.
