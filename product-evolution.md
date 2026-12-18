# How MindVault evolved

**Last updated December 17, 2026.** “How long did that recipe say to simmer the rice? And did it work last time?”

![A saved recipe becomes searchable by words and meaning. The cook links it to meal prep, checks the cited 15-minute simmer time, confirms the category, tries the recipe and records that the rice came out fluffy.](product-evolution.png)

*The rice recipe and its outcome are fictional.* [Open the overview at full size](product-evolution.png) · [Get the nine-slide presentation](evolution/MindVault-evolution.pptx) · [See the capability map](mindvault-capabilities.png)

[1 · Capture](evolution/01-capture.png) → [2 · Index](evolution/02-index.png) → [3 · Connect](evolution/03-connect.png) → [4 · Ask](evolution/04-ask.png) → [5 · Learn](evolution/05-learn.png) → [6 · Apply](evolution/06-apply.png) → [7 · Track](evolution/07-track.png)

**Try it in your library.** Open **Product evolution** in the app footer. Under **Try it live**, search for a phrase or ask a question. Check the original, then choose **Use this idea** on a search result or **Use this answer** on a cited reply. You can close the editor without saving. To try a real review, create an experiment with today’s date, return to **Home** and record the outcome. [Follow the steps](next/README.md#apply-and-track) or [see what we tested](#product-evaluation).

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

**Evidence** The [workshop plan](saturday-plan.md) records the target. The [initial snapshot](https://github.com/Kanchanedb/mindvault-private/commit/caff988ca11dfe294d648895f9217a474875a3c6) contains the replacement and the retired prototype.

### 04 · Bring the Mac library to iPhone Safari

*Dec 12–13 · Platform · Owner verified*

**Trigger** The owner could open MindVault on the Mac and wanted to use the same screenshots on a phone without uploading them to a cloud service.

**Decision** Serve one responsive web app over HTTPS from the Mac. Use an owner sign-in and a local certificate trusted on each device. Start with the same home Wi-Fi.

**Trade-off** The Mac must be awake and reachable. The owner reported that the Wi-Fi IP address worked when the local hostname did not. Native iOS capture and remote access remain future work.

**Evidence** The owner confirmed access by IP. The [December 13 access notes](https://github.com/Kanchanedb/mindvault-private/commit/8bbd2236242347fa4a04bb35b9808e99876db97c) and [launch script](next/scripts/run-local-network.sh) record the setup.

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

**Evidence** The [organization change](https://github.com/Kanchanedb/mindvault-private/commit/72b515312ab1016d25aa4427fea395e45297901a) and [filter tests](next/api/tests/test_topic_search.py) record how linked-only browsing works.

### 07 · Make review, identity and provenance understandable

*Dec 13 · Product · Implemented*

**Trigger** Abstract review labels and single-letter chat avatars made it difficult to see who said something or what action was expected.

**Decision** Name the two speakers, explain review states, and distinguish proposed labels from owner decisions. Keep “Your ideas, connected” and use the orbit and connected dots across the app and icons.

**Trade-off** More explicit labels take space. They make the distinction between a saved source, a model suggestion and an owner choice visible.

**Evidence** The [interface and branding checkpoint](https://github.com/Kanchanedb/mindvault-private/commit/72b515312ab1016d25aa4427fea395e45297901a) precedes the later split between category confirmation and full screenshot review.

### 08 · Move beyond one pair of similar images

*Dec 13 · Discovery · Implemented*

**Trigger** A connection between two nearly identical captures left out other related screenshots. The owner wanted to see the surrounding topic.

**Decision** Add topic groups, up to five nearby matches for a selected screenshot, a collapsible set of topics to revisit and a library map. Keep the list for exact organization and editing.

**Trade-off** Similarity suggests shared subject matter. Repeated images can dominate a cluster, and a threshold can exclude a useful neighbor.

**Evidence** The [topic map milestone](https://github.com/Kanchanedb/mindvault-private/commit/c7c7d356067f279f8f071894d011d5de05648a6d) and [grouping rules](next/api/app/topics.py) show how the library expanded beyond pairs.

### 09 · Keep a record of the build as it changes

*Dec 13 · Product · Implemented*

**Trigger** The weekly handout asked for decisions, trade-offs, evidence and learning. A list of shipped features lost the reasons behind them.

**Decision** Give weekly submissions permanent identities, retain finalized editions and prepare reviewable builder notes. Keep this product history separate from the weekly publishing workflow.

**Trade-off** A public weekly submission needs a deliberate privacy review. A local decision entry alone must never publish a post or change a finalized submission.

**Evidence** The [Week 1 handout](portfolio/handouts/week-01/MindVault-Week-1.pdf) and [demo](portfolio/handouts/week-01/MindVault-Week-1-Demo.mp4) show the early topic map. Their counts describe that build. The [portfolio guide](portfolio/README.md) explains the separate publishing process.

</details>

<details>
<summary><strong>10–13 · Ask</strong> — “15 min” came with a citation you could check. The daily briefing could bring the recipe back a week later.</summary>

![MindVault finds the simmering instruction when you ask the question. The answer cites the recipe so you can check the original.](evolution/04-ask.png)

### 10 · Make the answer lead back to the right screenshot

*Dec 13–15 · Retrieval · Implemented*

**Trigger** A recipe answer could name the right dish while displaying unrelated prompt and email screenshots. Tightening validation sometimes replaced a useful answer with a long OCR dump.

**Decision** Combine text and semantic retrieval, select relevant passages and verify factual claims. Show the sources cited by the answer. Handle a request for recurring themes separately from a question asking for one fact.

**Trade-off** Verification can withhold an answer when evidence is weak. Theme summaries are interpretations, and individual facts still need support.

**Evidence** The [grounded retrieval milestone](https://github.com/Kanchanedb/mindvault-private/commit/31747e0db9e920e613dea1e452e59b3c09fe8379) includes the [recipe and evidence cases](next/api/eval/ask_quality.py). The December 15 local rerun passed all 13 authored cases.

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

*Dec 15 · Capture · Implemented*

**Trigger** Expanding a tall screenshot left its lower portion out of reach. That made a citation hard to verify.

**Decision** Use a shared screenshot viewer with a scrollable image area and a reachable close control across the app.

**Trade-off** A fitted image is easier to inspect at a glance. The viewer also needs enough room to scroll through a full-size phone capture.

**Evidence** The [shared viewer](next/web/src/App.jsx) and [scroll layout](next/web/src/styles.css) were exercised in desktop and phone-width browser tests.

</details>

<details>
<summary><strong>14–21 · Learn</strong> — Your corrections helped MindVault recognize other recipes. Recurring subjects became ideas for new categories.</summary>

![Useful and Applied affect reminders. A confirmed category teaches MindVault how to file similar screenshots. Recording the outcome remains an open question.](evolution/05-learn.png)

### 14 · Let new categories look back through the library

*Dec 15 · Organization · Implemented*

**Trigger** A newly created category could miss everything saved before it existed. The earlier classifier relied on fixed OCR keyword rules.

**Decision** Scan the whole library on creation or edits. Combine names, descriptions, keywords, vector similarity and confirmed examples. Show match reasons, support bulk review and Undo, and protect owner choices including an explicit Unsorted.

**Trade-off** Existing files need approval before they move. A category decision protects the label without claiming that every word of OCR was reviewed.

**Evidence** The [matching engine](next/api/app/category_matching.py) and [regression cases](next/api/tests/test_categories.py) cover ambiguous candidates, dismissals and OCR retries.

### 15 · Replace fixed operational rules with editable profiles

*Dec 15 · Organization · Implemented*

**Trigger** The first review queue treated automatic filing as opt-in for every category. The owner wanted newly created categories to work immediately.

**Decision** Move live category rules to PostgreSQL. Seed starter data once. Enable automatic filing of strong future matches by default for custom categories. Keep starters review-first and preserve explicit opt-outs.

**Trade-off** The best match still needs corroboration and separation from the runner-up. A provisional label cannot reinforce itself as a confirmed example.

**Evidence** The [one-time migration](next/api/app/database.py) and [starter data](next/api/app/starter_categories.json) document the change. A restart test preserved edited rules and disabled switches.

### 16 · Add a visual signal alongside OCR

*Dec 15 · Capture · Pilot*

**Trigger** A TV title was clearly visible on a poster but missing from extracted text. A custom entertainment category had one confirmed example and three weak suggestions.

**Decision** Run Qwen3-VL 4B locally on selected images. Save descriptions, topics and possible titles separately. Compare visual descriptions alongside text when ranking categories. Keep generated context out of cited answers.

**Trade-off** Vision takes extra time and misread a stylized title on a collage. It is optional for each upload batch and removable in the editor.

**Evidence** In a four-image pilot, the three pending matches went from Possible to Strong. Existing assignments stayed unchanged. This small development sample cannot establish accuracy across the library. See [visual ranking rules](next/retrieval.md#what-local-vision-adds).

### 17 · Rename, merge and archive categories

*Dec 15 · Organization · Implemented*

**Trigger** Editable rules still left no central place to see counts, rename a category, consolidate overlap or stop using an old category.

**Decision** Add [Manage categories](next/README.md#manage-categories) with stable IDs, filed and confirmed counts, pending matches and filing switches. Keep former names searchable. Preview a merge before moving screenshots and let the owner restore an archived category.

**Trade-off** The destination keeps its rules. Undo covers the latest merge while the affected records are unchanged. Deleting a screenshot clears that Undo. Archiving pauses assignments while keeping existing screenshots accessible.

**Evidence** The [management evaluation](next/api/eval/category_management.py) exercised collisions, conflicting decisions, a stale preview and Undo after a later edit. Desktop and phone-width browser runs covered the whole flow.

### 18 · Suggest AI-generated category keywords

*Dec 15 · Organization · Implemented*

**Trigger** Naming a category is easy. Writing a useful description and a list of synonyms for every topic adds work.

**Decision** Let the local model [draft a description and keywords](next/README.md#ai-generated-category-keywords) from the category name, its rules and up to five confirmed examples. The owner can inspect the examples, select terms, edit the draft or skip it entirely.

**Trade-off** The model can recommend broad or irrelevant terms. Nothing is applied until the owner chooses and saves it. Manual editing remains available when Ollama is offline.

**Evidence** The [local drafting service](next/api/app/category_enrichment.py) generated suggestions for a new label and an existing category with two confirmed examples. Browser checks verified that drafts stayed unsaved until approval. [Offline tests](next/api/tests/test_category_management.py) checked that fallback keywords occurred in at least two confirmed examples.

### 19 · Enable Auto-file across the personal library

*Dec 15 · Organization · Owner preference*

**Trigger** Two custom categories already filed strong matches automatically. Four starter categories still required manual approval, even for clear matches.

**Decision** Enable [Auto-file](next/README.md#auto-file) for all six active categories in the owner’s library. Keep the switch independent for each category and preserve the existing defaults for fresh installations.

**Trade-off** Clear matches require less manual filing, but a strong prediction can still be wrong. Automatic labels remain provisional. Close calls stay Unsorted, and the owner can review older screenshots separately.

**Evidence** The saved settings showed six of six active categories enabled, up from two. A before-and-after check found the same assignments and review states on all 80 existing screenshots.

### 20 · Use adaptive confidence thresholds for category matches

*Dec 15 · Organization · Implemented*

**Trigger** The same confidence rules applied to a broad subject with many examples and a new one with very few. Enabling Auto-file everywhere increased the importance of avoiding mistaken assignments.

**Decision** Replay confirmed and dismissed matches for each category. Remove each screenshot from its own examples. Adopt a stricter or more flexible rule only when enough comparisons support the change. Show the counts and rule in [Matching confidence](next/README.md#matching-confidence).

**Trade-off** The replay favors review when an automatic label might be wrong. Sparse categories stay standard. Past choices are a limited guide to future accuracy.

**Evidence** Two categories qualified for comparison and retained Standard. Four needed more examples. The replay reproduced 25 of 30 named choices as strong matches, missed five and made zero incorrect strong matches. In [database checks](next/api/eval/category_management.py), correcting a match tightened the rule and withdrawing the correction restored it.

### 21 · Add automatic discovery of new categories

*Dec 15 · Discovery · Implemented*

**Trigger** Choosing names and entering rules still required the owner to notice a recurring subject first. A useful group could be spread over several labels or remain Unsorted.

**Decision** Use related screenshots and repeated words to propose editable [category ideas](next/README.md#category-ideas). Show the original screenshots and let the owner create, hide or restore a group. Review older screenshots separately before changing their labels.

**Trade-off** A group may reflect a shared author or repeated layout. Its suggested name can need editing. The minimum of three distinct screenshots favors recurring subjects over occasional interests.

**Evidence** The [discovery scan](next/api/app/category_discovery.py) found five candidate groups in an 80-screenshot snapshot. A separate test library remembered hidden groups across restart. Browser checks covered inspecting originals, restoring an idea, renaming a draft and creating a category without moving existing screenshots.

</details>

<details>
<summary><strong>22 · Try it live</strong> — Search your own library and check what supports an answer.</summary>

### 22 · Turn the product history into a visual guide

*Dec 15 · Product · Implemented*

**Trigger** A long list of decisions made it hard to see how one screenshot became a source for an answer.

**Decision** Start with five illustrated chapters, from Capture through Learn. Let the owner follow a fictional recipe, then search the current library and ask a question with sources they can open. The next two milestones extend the guide through Apply and Track.

**Trade-off** The example always has a clear answer. A live question can uncover a gap in the saved evidence.

**Evidence** The [visual guide](next/web/src/ProductEvolution.jsx) links each [illustrated chapter](next/web/src/EvolutionStory.jsx) to its decisions. [Live search and Ask](next/web/src/EvolutionLive.jsx) use the signed-in library.

</details>

<details>
<summary><strong>23 · Apply</strong> — Turn the cited cooking time into a Sunday experiment.</summary>

![Use this answer keeps the source with an experiment called “Try the 15-minute simmer”. The cook sets a Sunday review and chooses Create action.](evolution/06-apply.png)

### 23 · Turn a screenshot or cited answer into an action

*Dec 15 · Apply · Implemented*

**Trigger** An Applied mark recorded that someone used a screenshot. A second attempt, a decision based on several sources or a draft for later had no place to go.

**Decision** Give Actions its own place in the Mac and phone navigation. Save each task, decision, draft or experiment with its sources, an optional goal and a review date the owner can clear. From Ask, keep the question, answer and original citation numbers. Let the owner write the plan or edit a local suggestion before saving.

**Trade-off** Creating an action requires a title and a source. A quick Applied mark still works independently. Removing a cited screenshot clears the stored answer, while the owner’s plan and any result survive.

**Evidence** In a temporary library, a local model suggested a basil-growing experiment from two screenshots. Browser checks covered editing and saving it. The [workflow evaluation](next/api/eval/action_workflow.py) checks all four action types, repeated use, citation order, duplicate submissions and source deletion.

</details>

<details>
<summary><strong>24 · Track</strong> — Record how the rice turned out and decide whether the result should influence suggestions.</summary>

![A due reminder opens a review. The cook chooses Worked, writes “The rice came out fluffy” and saves the outcome. Changing future suggestions is optional.](evolution/07-track.png)

### 24 · Separate doing the work from knowing whether it helped

*Dec 15 · Track · Implemented*

**Trigger** Completing an experiment can take a day. Seeing the result can take a week. Counting opens or completed tasks alone leaves the outcome unknown.

**Decision** Bring scheduled reviews back on Home even when the source has stopped appearing in recommendations. Let the owner mark an action done, then record Worked, Partially worked or Didn’t work with an optional note. Show reviewed actions and distinct sources in Analytics → Knowledge impact. Keep the effect on suggestions off until the owner opts in.

**Trade-off** Outcomes reflect the owner’s experience. They cannot establish which screenshot caused a result. Only an opted-in positive or negative result can adjust ranking for its goal or, without a goal, future briefings. Editing or reopening an action can withdraw that signal.

**Evidence** The [database evaluation](next/api/eval/action_workflow.py) checks scheduled reviews, corrections, conflicting edits and feedback scope. [Analytics](next/api/app/analytics.py) counts each reviewed action once even if it has several sources. [The product evaluation](#product-evaluation) separates these checks from questions about everyday usefulness.

</details>

<details>
<summary><strong>25–26 · Home and evaluation</strong> · A due review gets the first slot and a timeout gets its own verdict.</summary>

### 25 · Show one item on Home

*Dec 17 · Home · Implemented*

**Trigger** Several ideas competed with a scheduled check-in on the first screen.

**Decision** Show one item, place due reviews first and provide a count and a next control. Keep the current selection on refresh when it is still available.

**Trade-off** A focused view hides other options until the owner advances. Whether it improves completion remains an open question.

**Evidence** The [Home tests](next/web/tests/home.test.mjs) exercise a due review before two ideas, two ideas alone and a new library. Run `node --test tests/*.test.mjs` from next/web after installing its packages.

### 26 · Reject a timeout in the Ask evaluation

*Dec 17 · Evaluation · Verified*

**Trigger** A loose match on words in an empty-source reply counted a simulated service failure as an appropriate refusal.

**Decision** Require the explicit no-evidence reply with zero sources. Record service and verification failures separately.

**Trade-off** Wording changes now require a conscious change to the evaluation. A small set of invented text cannot measure OCR or real-world accuracy.

**Evidence** The [regression tests](next/api/tests/test_eval_ask.py) reject a timeout. The [public rerun](https://github.com/Kanchanedb/mindvault/blob/c41fb42bb88f4324dad0b42e35667ecdcae68c74/docs/evaluation-results.md) had eight supported answers, five genuine abstentions and no service failures.

</details>

<details>
<summary><strong>27 · Vision-assisted retrieval</strong> · Find a diagram by appearance, then check a fact against the original.</summary>

### 27 · Find the image by appearance and cite saved evidence

*Dec 17 · Search · Implemented*

**Trigger** The previous visual analysis could suggest a category, yet a search for the arrows in a diagram could miss the original.

**Decision** Add [visual retrieval](next/api/app/visual_retrieval.py) to Library and Ask. Match saved descriptions, topics, possible titles and a separate vector. Show possible images separately when no citation is available.

**Trade-off** The model described a white square in each row of a chart that had only one. A generated clue can help locate an image and still be wrong about a detail.

**Evidence** In the [public comparison](https://github.com/Kanchanedb/mindvault/blob/main/docs/evaluation-results.md#vision-assisted-retrieval), text search placed the target first 3 times in 12 searches, the first visual prompt 6 times and the revised prompt 10 times. The same four diagrams guided the revision. [Citation tests](next/api/tests/test_visual_retrieval.py) keep generated clues out of the answer.

</details>

<details>
<summary><strong>28 · Evaluate retrieval across the library</strong> · Repeat the same searches after expanding visual coverage.</summary>

### 28 · Measure gains and regressions after a full rescan

*Dec 17 · Evaluation · Verified*

**Trigger** Four public illustrations could not show how visual ranking would behave with many competing screenshots.

**Decision** Freeze 80 appearance queries, 79 saved-text queries and the query vectors. Refresh only visual descriptions and embeddings. Compare the intended original at first place and in the top five.

**Trade-off** A competing visual match displaced one intended result from first to third. The same local model generated the appearance queries and descriptions with different prompts, so independent human queries remain an open check.

**Evidence** The [anonymized comparison](https://github.com/Kanchanedb/mindvault/blob/main/docs/evaluation-results.md#full-library-retrieval-check) shows 120 to 141 first-place hits and 148 to 157 top-five hits. All 80 original file hashes and nonvisual screenshot fields stayed unchanged.

</details>

<details>
<summary><strong>29 · Investigate ranking failures</strong> · Equal scores can hide different misses.</summary>

### 29 · Protect agreement between retrieval signals

*Dec 17 · Search · Verified*

**Trigger** Ask and Library each missed two targets in their top five. Only the text miss was shared. A separate leader of both text rankings had fallen to third.

**Decision** Make all-term text priority consistent. Protect a shared text leader with supporting visual words. Give multiword visual hits priority when corroborated by a keyword hit or visual similarity. Keep candidate limits and citation rules unchanged.

**Trade-off** The reconstructed queries matched earlier aggregate scores. The original phrase files were removed, and performance on independently written queries is unmeasured.

**Evidence** The [ranking tests](next/api/tests/test_ranking_replay.py) reproduce the failures with invented data. The [anonymized replay](https://github.com/Kanchanedb/mindvault/blob/main/docs/evaluation-results.md#ranking-replay) improved first hits from 141 to 151 and top-five hits from 157 to 159 on both paths.

</details>

<details>
<summary><strong>30 · Write searches from memory</strong> · Collect the wording before showing the originals.</summary>

### 30 · Separate human search intent from model descriptions

*Dec 17 · Evaluation · Ready for input*

**Trigger** The revised ranking found all 159 development targets in the top five. I had used those searches to investigate failures. Would that improvement carry over to my own words?

**Decision** Open Search evaluation in the app footer. Lock 12 searches from memory, then select all acceptable originals in a gallery without rankings. Compare the earlier and revised orders for both Library and Ask before generating any answer.

**Trade-off** The owner writes and judges the searches. Unidentified cases stay in the totals and receive zero credit on both sides. This pilot can reveal failures on one familiar library.

**Evidence** The [collection tests](next/api/tests/test_human_evaluation.py) and [paired ranking tests](next/api/tests/test_evaluation_ranking.py) passed with invented inputs. The [public protocol](https://github.com/Kanchanedb/mindvault/blob/main/docs/human-evaluation.md) records what will be measured. Human results are pending.

</details>

## Decisions still open

<details>
<summary>Do the follow-ups arrive at the right time? Explore this and three other open questions.</summary>

- **Measure accuracy.** Compare historical results with corrections on new uploads and review the preference for avoiding wrong assignments.
- **Improve discovery.** Check whether proposed groups match the owner’s interests and whether suggested names are clear enough to keep.
- **Follow-up quality.** Check how often review dates help, how many actions receive a result and whether optional learning improves recommendations.
- **Expand access.** Evaluate native iPhone capture, secure backup and recovery, remote access and eventual public distribution separately.

</details>

## Product evaluation

**December 15, 2026.** The production web build and 181 API tests passed. Both database evaluations ran with temporary data. The [recommendation replay](next/api/eval/recommendation_quality.py) returned 17 relevant results across 18 available places before feedback and 18 after feedback. The six authored scenarios check expected behavior. The owner’s ratings and outcomes are the evidence for everyday usefulness.

<details>
<summary>December 15, 2026 · Apply and Track</summary>

![The disposable test library had four reviewed actions, two distinct screenshots used and zero quick Applied marks. The examples cover a task, decision, draft and experiment.](product-evaluation-actions.png)

| Check | Observed in a temporary library | Next check |
|---|---|---|
| Source traceability | A cited answer retained its original numbers. Deleting a source cleared the answer while preserving the owner’s result. | Check whether source links provide enough context after a week. |
| Follow-up | The due experiment appeared on Home after a reload. Recording an outcome removed it. An older version could not overwrite a later change. | Try a real review on iPhone Safari and check the date after the Mac wakes. |
| Measurement | Four actions using two screenshots counted as four uses and two distinct sources. An outcome affected only its selected scope when explicitly enabled. | Compare the relevance of suggestions before and after opting in. |

**How to read the totals.** The [test library](next/api/eval/action_workflow.py) had one experiment with two sources. A task, a draft and a decision each reused one of them. The scripted results were one Worked and three Partially worked. The four reviews left the quick Applied count at zero. These figures demonstrate counting rules. They say nothing about the owner’s success rate.

**Walkthrough check.** Browser checks covered all eight views, including the overview, at widths of 320, 390, 435, 886 and 1280 pixels. In a temporary library, the sample reply cited only source 2. The action kept that number and excluded the uncited source. After saving a result, Analytics showed the reviewed action. A separate check used local AI to draft an experiment. These browser checks leave physical iPhone Safari and daily usefulness open. [Repeat the database checks locally](next/README.md#tests-and-build).

</details>

<details>
<summary>December 15, 2026 · Evidence and next checks for four category features</summary>

![MindVault category evaluation. The replay of 30 past category choices produced 25 strong matches, five misses and no incorrect strong matches. Accuracy on new uploads and testing on an iPhone remain open.](product-evaluation.png)

| Feature | Evidence from this release | What to evaluate next |
|---|---|---|
| [Rename, merge and archive](next/README.md#rename-merge-and-archive-categories) · 17 | A test library retained assignments and feedback through a rename. A merge resolved conflicting feedback, Undo restored it, and the app blocked stale changes. Archive and restore preserved the filing preference. | Check the preview, confirmation and Undo controls on physical iPhone Safari. |
| [AI-generated keywords](next/README.md#ai-generated-category-keywords) · 18 | Local drafts worked for a new category and for an existing category with confirmed examples. The owner could select individual terms or cancel without saving. Tests covered the offline fallback. | Compare the relevant and irrelevant matches produced by the original rules and the keywords the owner keeps. |
| [Adaptive confidence thresholds](next/README.md#matching-confidence) · 20 | Two of six active categories had enough examples to compare rules. Both retained Standard. The remaining four were gathering examples. In a separate test, correcting a match tightened a rule and withdrawing the correction restored it. | Compare incorrect assignments and missed matches on later uploads. Keep those results separate from the data used to choose a rule. |
| [Automatic category discovery](next/README.md#category-ideas) · 21 | The scan proposed five groups across 80 screenshots. A test library retained a hidden group across a restart and allowed it to be restored. Creating a category left existing labels in place. | Review which ideas the owner creates, renames or hides. Check whether separate proposals cover the same subject. |

**How to read the replay.** Of 32 protected choices, 30 had a named category and two were explicitly Unsorted. MindVault reproduced 25 of the 30 named choices as strong matches and missed five. No incorrect strong matches appeared in the replay. Each screenshot was excluded from its own examples. The same choices informed rule selection, so future accuracy remains unmeasured. The two Unsorted choices counted only as comparisons.

The [automated tests and database evaluation](next/README.md#tests-and-build) use controlled examples. Browser checks covered desktop and 390 px and 320 px widths. The earlier iPhone access check established connectivity. Verification of these four workflows on a physical iPhone remains open.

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

For a new illustrated chapter, follow the same fictional recipe through one more user action. See the [illustration prompts](evolution/illustration-prompts.md) for the visual references and exact wording. Save a 16∶9 PNG under [evolution](evolution/). Update the overview, this record and [chapter list](next/web/src/EvolutionStory.jsx) with the new decision range. Embed the same PNGs in the [deck](evolution/MindVault-evolution.pptx), with alt text and speaker notes. Keep evaluation figures in their own dated section.

Run `.venv/bin/python -m unittest discover -s tests -p test_evolution.py` from `next/api` to check the milestone order, image links and embedded artwork. Rebuild from `next/web` with `npm run build` and check the chapter controls at desktop and phone widths.

```markdown
### NN · Short decision title

*Date or documented checkpoint · Track · Status*

**Trigger** What problem or observation caused the change?

**Decision** What did we choose?

**Trade-off** What did we give up or leave unresolved?

**Evidence** What did we observe and where can a reader check it?
```

</details>
