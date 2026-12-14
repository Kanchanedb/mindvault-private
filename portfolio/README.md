# Publishing a MindVault weekly submission

The portfolio's Build in Public section reads the public `feed.json` on the `portfolio-archive` branch. The app and the portfolio remain separate. There are no new app dependencies, personal tokens or Site deployment credentials.

1. Copy `portfolio/submission.template.json` to `portfolio/submissions/<your-stable-id>.json`. Set the ID to the filename without its extension. Fill in the real ISO week, title and objectives or shipped capabilities. Replace all placeholders.
2. Keep status as `draft` while writing. Include only public, verified details. Documentation links can point to multiple project or architecture documents. Use HTTPS links for demo videos, repositories and releases. Leave unknown optional links null and lists empty. Record measurements with units, context and a source where available. Never include private screenshots, secrets or personal data.
3. Set status to `final` and merge into `main`. GitHub Actions validates the submission and writes the archive. Check **Actions → Publish finalized portfolio submissions**. A green run makes the record available on the existing portfolio after GitHub's public file cache refreshes. The archive and each revision remain in Git.
4. Each ID is permanent. Deleting or returning the source to draft does not retract an archived entry. For a correction, add a new ID and identify the earlier submission in its title or documentation. Use a separate reviewed process if sensitive information must be removed.

The workflow can also be rerun manually on main. It requires GitHub Actions and contents-write access on the archive branch. Failed validation or a rejected push leaves the previously published archive in place. Only records deliberately marked final are imported. A roadmap item, release or ordinary app commit alone never creates an entry.

Text sections are arrays of strings. Each documentation link uses `{"label": "...", "url": "https://..."}`. Demo, repository and release use the same object or null. Each decision uses `{"decision": "...", "tradeoff": "..."}`.
