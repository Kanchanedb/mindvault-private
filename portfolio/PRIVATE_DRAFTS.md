# MindVault's private builder ledger and LinkedIn drafts

Open `portfolio/linkedin-drafts/START-HERE.md` on the owner's Mac for the retrospective reading order, progress overview and recommended tests. Open `LEDGER.md` in that folder for the skills and evidence. Each dated Markdown file is one complete, editable LinkedIn post. The existing writer can add future work directly from the local build. No submission, final status, release, GitHub token or network service is required.

## Instructions for the writer

Use the original MindVault checkout on the Mac. A fresh checkout or isolated worktree cannot see this private history. If the expected ledger or hidden history is missing on an established installation, stop and report it. Never rebuild over existing files. Use Python 3.10+ and Git. Run from the directory containing `product-evolution.md`.

1. **Scan once for daily progress.** Run `python3 -B portfolio/draft_queue.py scan`. If `status` is `skip`, make no daily changes. On Friday also run `python3 -B portfolio/draft_queue.py scan --weekly`, even if daily skipped. A weekly review covers work since Monday in New York time. The CLI itself never schedules anything.
2. **Read the evidence.** Compare the returned `changed` paths to the last ledger entries. Read the relevant milestone in `product-evolution.md`, its rationale in `decisions.md`, and the actual implementation, tests or evaluation. Check `git log --oneline BASE..HEAD -- PATH` and `git diff BASE HEAD -- PATH` when the base exists. Inspect `git diff HEAD -- PATH` for local edits and read relevant new untracked source files directly. Substitute the actual revisions and eligible paths from the scan. An unchanged commit ID can still have new work. Check local edits against the previous account before claiming a change.
3. **Choose one useful lesson.** Look for a consequential decision, a failure, a changed assumption or a new measurement. Compare the angle, evidence, opening and takeaway with `previous`, the ledger and the current editable posts. A weekly story must connect multiple decisions to a distinct lesson. Skip repetitions, formatting, routine maintenance and unsupported claims. If there is no meaningful progress, do nothing. A reviewable snapshot is only a candidate. Quiet editorial skips need no file. For a real skill with no worthwhile post, append a ledger entry without `post`.
4. **Verify scope.** Run focused local tests when feasible. Record what was tested, what passed or failed, sample size, date and remaining uncertainty. Distinguish plans, local work, synthetic exercises, pilots and observed results. Never infer outcomes or published status. Prefer public-safe hypothetical examples. Exclude private screenshots, OCR, notes, names, local identifiers, credentials and customer or employer details. Never read the personal database, certificates or private exports to generate a post.
5. **Write in Kanchan's voice.** Use first person as an enterprise AI executive building MindVault through GenAcademy. Open with a concrete tension. Show the decision, rejected assumption, trade-off and next test. End with a useful implication or a specific question. Use natural paragraphs and plain language. Keep file paths, proofs and internal review notes in the ledger.
6. **Save once.** Send a JSON array through standard input. Pass the exact token from that scan. For a weekly save, include `--weekly` on both commands. Bundle additional evidence-only entries in the same array. The initial retrospective can seed multiple posts. Later reviews allow at most one new post per save. If the evidence changes, scan again and recheck it. Return the new absolute paths and any unverified claims for review.

```sh
python3 -B portfolio/draft_queue.py save --snapshot "$snapshot" < "$private_input"
python3 -B portfolio/draft_queue.py save --weekly --snapshot "$weekly_snapshot" < "$private_weekly_input"
```

The filenames above are placeholders for private input streams. Prefer passing JSON directly on stdin. Never write the payload in a tracked directory. Send only the command matching the current scope. The following illustrates the input shape. Replace every placeholder with verified material.

```json
[
  {
    "topic": "stable-specific-decision-slug",
    "milestone": "NN",
    "skill": "Skill demonstrated",
    "problem": "What broke or needed a decision?",
    "decision": "What changed?",
    "why": "Why was this approach chosen?",
    "tradeoff": "What did this cost or leave open?",
    "evidence": "Which test, observation or code path supports the claim?",
    "gap": "What should be tested next?",
    "angle": "What should another practitioner learn?",
    "sources": ["product-evolution.md"],
    "post": "Complete first-person post with paragraph breaks.\n\nKeep the evidence separate."
  }
]
```

Use one line per ledger field, a milestone number or a working label, and a stable lowercase topic without a date. At least one cited path must be a changed, existing source in the scan. Omit `post` for ledger-only entries. A later follow-up needs a materially different decision or measurement and a new topic. A changed title alone does not qualify.

## Guardrails and review

The scanner compares eligible working files by content. It reads selected product documentation, app code, tests, evaluations and scripts, including uncommitted edits. It excludes personal data directories, submissions, generated graphics, stylesheets and the queue itself. Committing the same bytes adds no new story. The weekly check uses a separate scope and allows one saved review per week. Repeated topics and normalized copies of original or edited posts are rejected. Similar ideas phrased differently still require the writer's judgment.

Keep the owner-only folder and its hidden `.history.jsonl` together. The history contains local revisions, source hashes, topics, filenames and content fingerprints. The helper appends to the ledger and creates new posts exclusively. Edit any post in place. Use the ledger's draft line for personal status updates. Add links or responses in the private review page only when explicitly confirmed. If saving is interrupted, inspect the files and history before retrying. Never overwrite or remove an existing post.

The queue must remain ignored by Git. Do not stage it, publish it, send it to LinkedIn or invoke the finalized submission workflow. This helper has no publishing integration. File permissions and Git exclusions provide local safeguards. They do not encrypt these files.

Run the isolated checks with `python3 -B -m unittest discover -s portfolio -p 'test_draft_queue.py'`.

## Check a post and back up the queue

Use the local `CONTENT-INDEX.md` beside the drafts to pair each proposed claim with code, a test, an observed result, a limitation and a short video idea. For a new post use the public case number, then verify the exact revision and all export links before sharing. Track the published URL and date only after publication. Keep raw sources and unapproved clips private.

From this checkout, set `PROJECT` to the parent directory containing the two article sources and `mindvault/`. Choose a new absolute archive name outside any repository on a private volume. The archive is owner-readable and unencrypted. For off-device copies use an encrypted destination. The application database and personal screenshots are outside the backup scope.

```sh
python3 -B portfolio/editorial_backup.py create "$PROJECT" "$ARCHIVE"
python3 -B portfolio/editorial_backup.py verify "$ARCHIVE"
python3 -B portfolio/editorial_backup.py restore "$ARCHIVE" "$NEW_DIRECTORY"
```

Restore only trusted backups. The restore directory must be new. Compare recovered files before choosing any changes to the originals.
