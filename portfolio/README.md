# MindVault portfolio and LinkedIn drafts

For proactive LinkedIn drafts, start with [the private writer guide](PRIVATE_DRAFTS.md). Run `python3 portfolio/draft_queue.py scan` from the MindVault checkout. The writer can work from local changes without a submission, a commit or a release. Find each editable post under `portfolio/linkedin-drafts/` on this Mac. Only the owner decides what to share.

## Publishing a MindVault weekly submission

The portfolio's Build in Public section reads the public `feed.json` on the `portfolio-archive` branch. The app and the portfolio remain separate. There are no new app dependencies, personal tokens or Site deployment credentials.

1. Copy `portfolio/submission.template.json` to `portfolio/submissions/<your-stable-id>.json`. Set the ID to the filename without its extension. Fill in the real ISO week, title and objectives or shipped capabilities. Replace all placeholders.
2. Keep status as `draft` while writing. Include only public, verified details. Documentation links can point to multiple project or architecture documents. Use HTTPS links for demo videos, repositories and releases. Leave unknown optional links null and lists empty. Record measurements with units, context and a source where available. Never include private screenshots, secrets or personal data.
3. Set status to `final` and merge into `main`. GitHub Actions validates the submission and writes the archive. Check **Actions → Publish finalized portfolio submissions**. A green run makes the record available on the existing portfolio after GitHub's public file cache refreshes. The archive and each revision remain in Git.
4. Each ID is permanent. Deleting or returning the source to draft does not retract an archived entry. For a correction, add a new ID and identify the earlier submission in its title or documentation. Use a separate reviewed process if sensitive information must be removed.

The workflow can also be rerun manually on main. It requires GitHub Actions and contents-write access on the archive branch. Failed validation or a rejected push leaves the previously published archive in place. Only records deliberately marked final are imported. A roadmap item, release or ordinary app commit alone never creates an entry.

Text sections are arrays of strings. Each documentation link uses `{"label": "...", "url": "https://..."}`. Demo, repository and release use the same object or null. Each decision uses `{"decision": "...", "tradeoff": "..."}`.

## Builder ledger for finalized submissions

The same publishing run also prepares a review copy under **Releases → MindVault builder ledger and LinkedIn drafts**. Sign in with write access to the repository. Keep that release unpublished. Its Markdown attachments contain one draft per ISO week, decision notes and links to the source commits. Nothing is sent to LinkedIn. A later finalized entry in the same week creates another edition. Existing editions are retained. If the drafting step fails after the public archive was saved, rerun the workflow to catch up.

For a useful post, describe one real decision in the weekly record. In `decisions`, record what you chose and the trade-off. In `reflection.options`, name the alternatives you actually considered. Use `why` for your reason and `howDecided` for the observation, comparison, test, feedback or constraint you used. Use `hurdle` for an actual error or obstacle, `designChange` for the before/after, and `nextStep` for a planned experiment. An optional `question` introduces the problem. Use `shipped`, `outcomes` and `lessons` for what happened and what you learned. Write complete, short sentences in your own voice. Leave unknown details empty. All reflection fields on finalized submissions are **public source material**. Only the composed post and review ledger are kept in the draft release.

Before posting, verify the claims and read the draft aloud. Keep one consequential choice, its effect on the user, one artifact a reader can inspect, and a lesson another operator could use. A missing metric is fine. Mark posting dates and recruiter responses in your own private tracking notes, not in public submissions.
