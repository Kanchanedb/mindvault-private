# How MindVault evolved

**Last updated December 15, 2026.** “I know I saved that recipe. How long did it say to simmer the rice?”

![MindVault reads “Simmer for 15 min” from a screenshot, indexes its words and meaning, and connects the recipe to meal prep. Ask cites the original for the 15-minute answer. Confirming the Recipes label guides future matches.](product-evolution.png)

*The rice recipe is fictional.* [Open the overview at full size](product-evolution.png) · [Get the seven-slide presentation](evolution/MindVault-evolution.pptx) · [See the capability map](mindvault-capabilities.png)

[1 · Capture](evolution/01-capture.png) → [2 · Index](evolution/02-index.png) → [3 · Connect](evolution/03-connect.png) → [4 · Ask](evolution/04-ask.png) → [5 · Learn](evolution/05-learn.png)

**Try it in your library.** Open **Product evolution** in the app footer. Choose a stage to see what changed. Under **Try it live**, use **Search** for a phrase you’ve saved or **Ask** a question about it. Open a result or cited source to check the original screenshot.

Milestones 13–21 describe local development, including the category experiments in **Learn**. This GitHub version includes the illustrated guide, live library search and cited answers.

## Milestones

<details>
<summary><strong>01–02 · Capture</strong> — The first Mac prototype could read text inside a screenshot.</summary>

![Tesseract reads “Simmer for 15 min” from the picture. MindVault keeps the original and the separate note “Try this on Sunday”.](evolution/01-capture.png)

### 01 · Start with a personal memory problem

*Early prototype · Product · Foundation*

**Trigger** Useful screenshots disappeared into a growing photo collection. Saving one said little about why its contents mattered.

**Decision** Start with screenshots the owner deliberately selects. Preserve the original, keep personal notes separate and treat a save as a signal of interest.

**Trade-off** Manual selection takes effort. It keeps unrelated photos outside the library and leaves interpretation to the owner.

**Evidence** The [first project brief](saturday-plan.md) defined capture, recall and one useful connection as the first complete experience.

### 02 · Prove local capture and OCR on the Mac

*Early prototype · Capture · Retired*

**Trigger** A screenshot is an image. Ordinary text search cannot read the sentence buried inside it.

**Decision** The first Mac-hosted Python web app kept originals, imported individual files and ZIPs, and extracted editable text locally. It preferred Tesseract and could use Apple Vision for text recognition.

**Trade-off** OCR made text searchable, but stylized lettering and image-heavy content could still disappear. The original remained the check on extraction errors.

**Evidence** The [original app](app/server.py) and [Apple OCR helper](app/ocr.swift) remain as historical evidence. This version and its PostgreSQL 14 service are retired.

</details>

<details>
<summary><strong>03–05 · Index</strong> — You could search the Mac library by words or meaning, even from iPhone Safari on home Wi-Fi.</summary>

![PostgreSQL combines exact word matches with matches by meaning. Each search result points to a whole screenshot.](evolution/02-index.png)

### 03 · Build the current app around a local database

*Dec 10–12 plan · Platform · Implemented*

**Trigger** The next experiment needed one searchable library, a mobile-friendly interface, semantic retrieval and a place to persist feedback.

**Decision** Move to React and Vite, FastAPI, PostgreSQL 17 and local file storage. Use pgvector columns and the native pg_pinecone index inside PostgreSQL. Run embeddings and chat through local Ollama.

**Trade-off** The Mac now needs several services. Choosing the native index kept the vector store local and avoided a hosted search dependency.

**Evidence** The [workshop plan](saturday-plan.md) records the target. The [initial snapshot](https://github.com/Kanchanedb/mindvault/commit/caff988ca11dfe294d648895f9217a474875a3c6) contains the replacement and the retired prototype.

### 04 · Bring the Mac library to iPhone Safari

*Dec 12–13 · Platform · Owner verified*

**Trigger** The owner could open MindVault on the Mac and wanted to use the same screenshots on a phone without uploading them to a cloud service.

**Decision** Serve one responsive web app over HTTPS from the Mac. Use an owner sign-in and a local certificate trusted on each device. Start with the same home Wi-Fi.

**Trade-off** The Mac must be awake and reachable. The owner reported that the Wi-Fi IP address worked when the local hostname did not. Native iOS capture and remote access remain future work.

**Evidence** The owner confirmed access by IP. The [December 13 access notes](https://github.com/Kanchanedb/mindvault/commit/8bbd2236242347fa4a04bb35b9808e99876db97c) and [launch script](next/scripts/run-local-network.sh) record the setup.

### 05 · Tell the owner what an upload actually did

*Dec 12–13 · Capture · Implemented*

**Trigger** Selecting several images looked like a single upload. The files had arrived, but the interface left the owner guessing.

**Decision** Summarize added images, duplicates, skipped ZIP entries and failures. Keep extraction and indexing status visible separately from import success.

**Trade-off** A saved original can be available before its text or semantic index is usable. The interface needs to show both states.

**Evidence** The [upload flow](next/web/src/App.jsx) and [import tests](next/api/tests/test_imports.py) cover the distinction.

</details>

<details>
<summary><strong>06–09 · Connect</strong> — You could link the recipe to a meal prep goal and find related dishes on the topic map.</summary>

![The rice recipe has a category and a meal prep goal. Dotted lines show suggested connections to other saved meals.](evolution/03-connect.png)

### 06 · Separate the subject from the reason for saving

*Dec 13 · Organization · Implemented*

**Trigger** A category described the subject. It could not explain which goal or project the screenshot might support. The owner also saw unlinked screenshots after choosing a goal.

**Decision** Add optional goal and project links, inline creation and visibly distinct filters on My library. Apply exact category and goal restrictions together before paging.

**Trade-off** A screenshot has one filed category and one optional goal or project link. It can still be relevant to several topics.

**Evidence** The [organization change](https://github.com/Kanchanedb/mindvault/commit/72b515312ab1016d25aa4427fea395e45297901a) and [filter tests](next/api/tests/test_topic_search.py) record how linked-only browsing works.

### 07 · Make review, identity and provenance understandable

*Dec 13 · Product · Implemented*

**Trigger** Abstract review labels and single-letter chat avatars made it difficult to see who said something or what action was expected.

**Decision** Name the two speakers, explain review states, and distinguish proposed labels from owner decisions. Keep “Your ideas, connected” and use the orbit and connected dots across the app and icons.

**Trade-off** More explicit labels take space. They make the distinction between a saved source, a model suggestion and an owner choice visible.

**Evidence** The [interface and branding checkpoint](https://github.com/Kanchanedb/mindvault/commit/72b515312ab1016d25aa4427fea395e45297901a) precedes the later split between category confirmation and full screenshot review.

### 08 · Move beyond one pair of similar images

*Dec 13 · Discovery · Implemented*

**Trigger** A connection between two nearly identical captures left out other related screenshots. The owner wanted to see the surrounding topic.

**Decision** Add topic groups, up to five nearby matches for a selected screenshot, a collapsible set of topics to revisit and a library map. Keep the list for exact organization and editing.

**Trade-off** Similarity suggests shared subject matter. Repeated images can dominate a cluster, and a threshold can exclude a useful neighbor.

**Evidence** The [topic map milestone](https://github.com/Kanchanedb/mindvault/commit/c7c7d356067f279f8f071894d011d5de05648a6d) and [grouping rules](next/api/app/topics.py) show how the library expanded beyond pairs.

### 09 · Keep a record of the build as it changes

*Dec 13 · Product · Implemented*

**Trigger** The weekly handout asked for decisions, trade-offs, evidence and learning. A list of shipped features lost the reasons behind them.

**Decision** Give weekly submissions permanent identities, retain finalized editions and prepare reviewable builder notes. Keep this product history separate from the weekly publishing workflow.

**Trade-off** A public weekly submission needs a deliberate privacy review. A local decision entry alone must never publish a post or change a finalized submission.

**Evidence** The [portfolio guide](portfolio/README.md) explains the archive, draft ledger and later visibility experiments.

</details>

<details>
<summary><strong>10–13 · Ask</strong> — “15 min” came with a citation you could check. The daily briefing could bring the recipe back a week later.</summary>

![MindVault finds the simmering instruction when you ask the question. The answer cites the recipe so you can check the original.](evolution/04-ask.png)

### 10 · Make the answer lead back to the right screenshot

*Dec 13–15 · Retrieval · Implemented*

**Trigger** A recipe answer could name the right dish while displaying unrelated prompt and email screenshots. Tightening validation sometimes replaced a useful answer with a long OCR dump.

**Decision** Combine text and semantic retrieval, select relevant passages and verify factual claims. Show the sources cited by the answer. Handle a request for recurring themes separately from a question asking for one fact.

**Trade-off** Verification can withhold an answer when evidence is weak. Theme summaries are interpretations, and individual facts still need support.

**Evidence** The [grounded retrieval milestone](https://github.com/Kanchanedb/mindvault/commit/31747e0db9e920e613dea1e452e59b3c09fe8379) includes the [recipe and evidence cases](next/api/eval/ask_quality.py). The December 15 local rerun passed all 13 authored cases.

### 11 · Find related material even when nothing was filed

*Dec 15 · Retrieval · Implemented*

**Trigger** A goal search missed relevant screenshots without notes, tags or explicit links. A strict filing filter and a topic question had been treated as the same task.

**Decision** Keep Linked only for exact filing and All related for discovery across the library. Use direct phrases, aliases and supported semantic connections. Keep topic discovery separate from timed suggestions.

**Trade-off** Broader recall includes possible matches that need judgment. The owner can rate a suggestion without making the source disappear.

**Evidence** The [FDE walkthrough](next/retrieval.md#one-topic-three-result-counts) compares linked, related and recommended results from one snapshot.

### 12 · Resurface older material and learn from feedback

*Dec 15 · Discovery · Implemented*

**Trigger** Saved knowledge is easy to forget. Useful reminders need timing and a way to tell the app when it has guessed poorly.

**Decision** Pin up to three daily cards on the Mac. Use goal focus, feedback and snoozes to rank reminders. Add reversible feedback throughout All related, optional opening history and local analytics.

**Trade-off** The briefing appears when Home opens. An open records attention and Applied records reported use. Neither establishes a successful outcome.

**Evidence** The [daily briefing](next/api/app/briefing.py), [recommendation evaluation](next/api/eval/recommendation_quality.py) and [analytics](next/api/app/analytics.py) separate those signals.

### 13 · Make the original readable wherever it opens

*Dec 15 · Capture · Local build*

**Trigger** Expanding a tall screenshot left its lower portion out of reach. That made a citation hard to verify.

**Decision** Use a shared screenshot viewer with a scrollable image area and a reachable close control across the app.

**Trade-off** A fitted image is easier to inspect at a glance. The viewer also needs enough room to scroll through a full-size phone capture.

**Evidence** The shared viewer and scroll layout were exercised in desktop and phone-width browser tests.

</details>

<details>
<summary><strong>14–21 · Learn</strong> — Your corrections helped MindVault recognize other recipes. Recurring subjects became ideas for new categories.</summary>

![Useful and Applied affect reminders. A confirmed category teaches MindVault how to file similar screenshots. Recording the outcome remains an open question.](evolution/05-learn.png)

### 14 · Let new categories look back through the library

*Dec 15 · Organization · Local build*

**Trigger** A newly created category could miss everything saved before it existed. The earlier classifier relied on fixed OCR keyword rules.

**Decision** Scan the whole library on creation or edits. Combine names, descriptions, keywords, vector similarity and confirmed examples. Show match reasons, support bulk review and Undo, and protect owner choices including an explicit Unsorted.

**Trade-off** Existing files need approval before they move. A category decision protects the label without claiming that every word of OCR was reviewed.

**Evidence** The matching engine and regression cases cover ambiguous candidates, dismissals and OCR retries.

### 15 · Replace fixed operational rules with editable profiles

*Dec 15 · Organization · Local build*

**Trigger** The first review queue treated automatic filing as opt-in for every category. The owner wanted newly created categories to work immediately.

**Decision** Move live category rules to PostgreSQL. Seed starter data once. Enable automatic filing of strong future matches by default for custom categories. Keep starters review-first and preserve explicit opt-outs.

**Trade-off** The best match still needs corroboration and separation from the runner-up. A provisional label cannot reinforce itself as a confirmed example.

**Evidence** The local migration seeded category rules once. A restart test preserved edited rules and disabled switches.

### 16 · Add a visual signal alongside OCR

*Dec 15 · Capture · Local pilot*

**Trigger** A TV title was clearly visible on a poster but missing from extracted text. A custom entertainment category had one confirmed example and three weak suggestions.

**Decision** Run Qwen3-VL 4B locally on selected images. Save descriptions, topics and possible titles separately. Compare visual descriptions alongside text when ranking categories. Keep generated context out of cited answers.

**Trade-off** Vision takes extra time and misread a stylized title on a collage. It is optional for each upload batch and removable in the editor.

**Evidence** In a four-image pilot, the three pending matches went from Possible to Strong. Existing assignments stayed unchanged. This small development sample cannot establish accuracy across the library.

### 17 · Rename, merge and archive categories

*Dec 15 · Organization · Local build*

**Trigger** Editable rules still left no central place to see counts, rename a category, consolidate overlap or stop using an old category.

**Decision** Add Manage categories with stable IDs, filed and confirmed counts, pending matches and filing switches. Keep former names searchable. Preview a merge before moving screenshots and let the owner restore an archived category.

**Trade-off** The destination keeps its rules. Undo covers the latest merge while the affected records are unchanged. Deleting a screenshot clears that Undo. Archiving pauses assignments while keeping existing screenshots accessible.

**Evidence** The management evaluation exercised collisions, conflicting decisions, a stale preview and Undo after a later edit. Desktop and phone-width browser runs covered the whole flow.

### 18 · Suggest AI-generated category keywords

*Dec 15 · Organization · Local build*

**Trigger** Naming a category is easy. Writing a useful description and a list of synonyms for every topic adds work.

**Decision** Let the local model draft a description and keywords from the category name, its rules and up to five confirmed examples. The owner can inspect the examples, select terms, edit the draft or skip it entirely.

**Trade-off** The model can recommend broad or irrelevant terms. Nothing is applied until the owner chooses and saves it. Manual editing remains available when Ollama is offline.

**Evidence** The local drafting service generated suggestions for a new label and an existing category with two confirmed examples. Browser checks verified that drafts stayed unsaved until approval. Offline tests checked that fallback keywords occurred in at least two confirmed examples.

### 19 · Enable Auto-file across the personal library

*Dec 15 · Organization · Local preference*

**Trigger** Two custom categories already filed strong matches automatically. Four starter categories still required manual approval, even for clear matches.

**Decision** Enable Auto-file for all six active categories in the owner’s library. Keep the switch independent for each category and preserve the existing defaults for fresh installations.

**Trade-off** Clear matches require less manual filing, but a strong prediction can still be wrong. Automatic labels remain provisional. Close calls stay Unsorted, and the owner can review older screenshots separately.

**Evidence** The saved settings showed six of six active categories enabled, up from two. A before-and-after check found the same assignments and review states on all 80 existing screenshots.

### 20 · Use adaptive confidence thresholds for category matches

*Dec 15 · Organization · Local build*

**Trigger** The same confidence rules applied to a broad subject with many examples and a new one with very few. Enabling Auto-file everywhere increased the importance of avoiding mistaken assignments.

**Decision** Replay confirmed and dismissed matches for each category. Remove each screenshot from its own examples. Adopt a stricter or more flexible rule only when enough comparisons support the change. Show the counts and rule in Matching confidence.

**Trade-off** The replay favors review when an automatic label might be wrong. Sparse categories stay standard. Past choices are a limited guide to future accuracy.

**Evidence** Two categories qualified for comparison and retained Standard. Four needed more examples. The replay reproduced 25 of 30 named choices as strong matches, missed five and made zero incorrect strong matches. In database checks, correcting a match tightened the rule and withdrawing the correction restored it.

### 21 · Add automatic discovery of new categories

*Dec 15 · Discovery · Local build*

**Trigger** Choosing names and entering rules still required the owner to notice a recurring subject first. A useful group could be spread over several labels or remain Unsorted.

**Decision** Use related screenshots and repeated words to propose editable category ideas. Show the original screenshots and let the owner create, hide or restore a group. Review older screenshots separately before changing their labels.

**Trade-off** A group may reflect a shared author or repeated layout. Its suggested name can need editing. The minimum of three distinct screenshots favors recurring subjects over occasional interests.

**Evidence** The discovery scan found five candidate groups in an 80-screenshot snapshot. A separate test library remembered hidden groups across restart. Browser checks covered inspecting originals, restoring an idea, renaming a draft and creating a category without moving existing screenshots.

</details>

<details>
<summary><strong>22 · Try it live</strong> — Search your own library and check what supports an answer.</summary>

### 22 · Turn the product history into a visual guide

*Dec 15 · Product · Implemented*

**Trigger** A long list of decisions made it hard to see how one screenshot became a source for an answer.

**Decision** Illustrate five stages with a fictional recipe. Let the owner explore those changes, search the current library and ask a question with sources they can open.

**Trade-off** The example always has a clear answer. A live question can uncover a gap in the saved evidence.

**Evidence** The [visual guide](next/web/src/ProductEvolution.jsx) links each [illustrated chapter](next/web/src/EvolutionStory.jsx) to its decisions. [Live search and Ask](next/web/src/EvolutionLive.jsx) use the signed-in library.

</details>

## Decisions still open

<details>
<summary>What happened when you tried the idea? Explore this and three other open questions.</summary>

- **Measure accuracy.** Compare historical results with corrections on new uploads and review the preference for avoiding wrong assignments.
- **Improve discovery.** Check whether proposed groups match the owner’s interests and whether suggested names are clear enough to keep.
- **Apply and track.** Explore decisions, drafts and experiments with outcome follow-up. Today’s Applied mark only records use.
- **Expand access.** Evaluate native iPhone capture, secure backup and recovery, remote access and eventual public distribution separately.

</details>

## Product evaluation

<details>
<summary>December 15, 2026 · Evidence and next checks for four category features</summary>

![MindVault category evaluation. The replay of 30 past category choices produced 25 strong matches, five misses and no incorrect strong matches. Accuracy on new uploads and testing on an iPhone remain open.](product-evaluation.png)

| Feature | Evidence from the local build | What to evaluate next |
|---|---|---|
| Rename, merge and archive · 17 | A test library retained assignments and feedback through a rename. A merge resolved conflicting feedback, Undo restored it, and the app blocked stale changes. Archive and restore preserved the filing preference. | Check the preview, confirmation and Undo controls on physical iPhone Safari. |
| AI-generated keywords · 18 | Local drafts worked for a new category and for an existing category with confirmed examples. The owner could select individual terms or cancel without saving. Tests covered the offline fallback. | Compare the relevant and irrelevant matches produced by the original rules and the keywords the owner keeps. |
| Adaptive confidence thresholds · 20 | Two of six active categories had enough examples to compare rules. Both retained Standard. The remaining four were gathering examples. In a separate test, correcting a match tightened a rule and withdrawing the correction restored it. | Compare incorrect assignments and missed matches on later uploads. Keep those results separate from the data used to choose a rule. |
| Automatic category discovery · 21 | The scan proposed five groups across 80 screenshots. A test library retained a hidden group across a restart and allowed it to be restored. Creating a category left existing labels in place. | Review which ideas the owner creates, renames or hides. Check whether separate proposals cover the same subject. |

**How to read the replay.** Of 32 protected choices, 30 had a named category and two were explicitly Unsorted. MindVault reproduced 25 of the 30 named choices as strong matches and missed five. No incorrect strong matches appeared in the replay. Each screenshot was excluded from its own examples. The same choices informed rule selection, so future accuracy remains unmeasured. The two Unsorted choices counted only as comparisons.

The local tests and database evaluation use controlled examples. Browser checks covered desktop and 390 px and 320 px widths. The earlier iPhone access check established connectivity. Verification of these four workflows on a physical iPhone remains open.

</details>

## How to read this record

<details>
<summary>Dates, pilots and evidence</summary>

Milestones follow the order of the product decisions. The first Git snapshot already included both applications. The workshop plan dates the intended work. Where the implementation date is uncertain, the timeline uses the first documented checkpoint. A local milestone can be tested before it is committed. Owner reports, small pilots and repeatable tests carry different kinds of evidence.

</details>

## Adding the next milestone

<details>
<summary>Instructions and Markdown template</summary>

Append a numbered entry under **Milestones** before the final closing `</details>`, or start a new group there. Update the group summary to match. Keep earlier decisions when a later one supersedes them. Cite a commit, test, observed result or owner report. Keep private originals, transcripts, addresses and credentials out of the record. Update the date and the [decision summary](decisions.md) when needed. The app reads this document when the timeline opens.

For a new illustrated chapter, follow the same fictional recipe through one more user action. Use a 16∶9 white canvas with navy ink (`#172c4d`), cobalt arrows (`#3159c9`), pale blue fills (`#eaf0fa`) and orange highlights (`#ff883e`). Save the PNG under [evolution](evolution/), add it to the [deck](evolution/MindVault-evolution.pptx) and this record, then update the chapter list and decision range in [EvolutionStory.jsx](next/web/src/EvolutionStory.jsx).

```markdown
### NN · Short decision title

*Date or documented checkpoint · Track · Status*

**Trigger** What problem or observation caused the change?

**Decision** What did we choose?

**Trade-off** What did we give up or leave unresolved?

**Evidence** What did we observe and where can a reader check it?
```

</details>
