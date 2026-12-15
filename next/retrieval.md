# How MindVault finds screenshots

**To find screenshots about Forward Deployed Engineering (FDE)**, open **My library → List**, clear the category and goal filters, and search for `FDE`. If you already selected **FDE leadership** in the goal filter, choose **Search all related**. You can leave notes, tags and goal links blank. The text in a screenshot can establish a connection on its own.

This guide covers the current app in `next/`. Start with the [FDE example](#one-topic-three-result-counts) or go directly to [filter order](#when-filters-apply), [hybrid search](#how-hybrid-search-ranks-results), [topic discovery](#how-topic-discovery-works), [suggestions](#how-suggestions-change-over-time), [Ask](#how-ask-chooses-evidence) or [troubleshooting](#when-a-screenshot-seems-to-be-missing).

## One topic, three result counts

In a December 2026 check of an 80-screenshot library, the same subject produced three useful answers.

| What the reader wanted | Where they looked | Result | Why |
|---|---|---:|---|
| What did I file here? | **My library → Goal or project → FDE leadership** | 1 | One screenshot had that exact saved link. |
| What might help me understand this topic? | **Home → For your goal → FDE leadership → All related** or unfiltered **My library** search for `FDE` | 15 | One direct match, two related matches and twelve connections passed the topic checks. |
| What should I look at now? | **Home → For your goal → Suggestions** | 2 | Two items passed the separate relevance, timing and feedback checks. This view has room for three. |

Twelve of the 15 results had neither a note nor a goal link. A separate check removed the links, notes, custom titles, tags and categories in memory and used embeddings of the extracted text. It recovered the same set. These counts describe one library at one point in time. The 14 inferred matches still need human judgment. **All related** means every item that passed the rules. It cannot guarantee that every relevant screenshot was recognized.

Open **How these matches were found** on Home for the current counts. Select a screenshot to read the original. If a result names another screenshot in blue, select that name to see the evidence for the connection. Browsing does not file either item under a goal.

## Which path runs

Retrieval means finding saved items that could help. Ranking orders those candidates. A filter decides which candidates can remain. An answer has a further requirement — the saved text must support what MindVault says.

```text
My library → List
  Empty search box        → Browse saved records
  Recognized topic        → Direct matches → Related matches → Connections
  Other search            → Keyword list + semantic list → Combined ranking
  All three paths         → Apply selected restrictions → Sort → Page

Home → For your goal
  All related             → Topic discovery across the library
  Suggestions             → Separate ranking with focus, history and timing

Home → Today’s briefing
  First eligible visit    → Idle screenshot + goal match + related pair
  Same day                → Recheck saved picks and suppress hidden items

Analytics                 → Count the whole library and feedback on this Mac

Ask your library
  Whole-library themes    → Group indexed screenshots → Explain up to 3 groups
  Show me screenshots…    → Library search → Count and link to results
  Facts or lists          → Hybrid search → Select passages → Check citations
```

The app chooses the path **before** ranking. Typing a goal name into search and selecting that goal in the filter express different intentions. A search for `FDE` can also take a different path from a factual question containing the same word.

## What gets indexed

On import, MindVault checks the file's SHA-256 hash. Uploading identical bytes returns the existing record. Different captures of similar material can coexist. Tesseract reads the screenshot on the Mac. This optical character recognition (OCR) step can save up to 100,000 characters per image. The original stays available for comparison.

| Saved information | Keyword search | Semantic search | Other uses |
|---|---|---|---|
| Extracted or corrected screenshot text | Yes | Yes | Direct topic matches, shared terms, excerpts and citations |
| Optional note | Yes | Appended to the text before embedding | Direct topic matches and separately labeled evidence about why you saved it |
| Saved title, original filename, category and tags | Yes | Excluded from the screenshot embedding | Direct topic matches. Category also has an exact filter. |
| Goal or project link | Excluded from keyword text | Excluded from the screenshot embedding | Exact membership, direct topic evidence and goal suggestions |
| Review label, ratings and snoozes | Excluded | Excluded | Review labels guide editing. Ratings and snoozes influence recommendations and the daily briefing. |

An **embedding** is a list of numbers representing the meaning of text. Local Ollama uses `nomic-embed-text` by default. It creates one 768-number vector per screenshot from the first 8,000 characters of the combined text and note. A long screenshot may leave little or no room for its note in the vector. Keyword search can still find words later in the stored text. The model compares text, so visual details that OCR missed may be absent from search.

Saving an edit refreshes the searchable fields and attempts to regenerate the vector. If the embedding model is unavailable during that save, the record can lose its previous vector. The original and stored text remain available. Use **Retry local semantic indexing** once the model is available again.

PostgreSQL stores the text, metadata and vectors locally. Its English full-text search handles words. The `vector` extension provides the vector column and cosine distance operator. MindVault creates a local `pg_pinecone` cosine index on that column. PostgreSQL chooses the query plan. Topic discovery also compares pairs of stored vectors directly in SQL. There is no request to hosted Pinecone in this setup.

## When filters apply

| Stage | Empty search in List | Search with text in List |
|---|---|---|
| 1. Choose candidates | Start with all saved records. | Search the whole library by topic or hybrid ranking. Apply the retrieval rules for that path. |
| 2. Restrict membership | PostgreSQL applies any selected category and goal ID in the database query. | The API checks the selected category, then the stored goal ID on the retrieved rows. Both must match when both are selected. |
| 3. Order | Newest first by default. Oldest and title are available. | Typing selects **Most relevant**. Newest, oldest or title can replace that ordering without changing membership. |
| 4. Count and page | Count eligible rows and return up to 24 per page. | Count all surviving matches before returning up to 24 per page. |

With a query, a screenshot outside the selected category can help identify a related screenshot inside it. The outside screenshot is then excluded from the displayed results. The app does not rerun the ranking inside each category.

- **Linked only** compares the saved goal or project ID. A name in OCR or a high similarity score cannot satisfy that restriction. Searching `FDE` while **FDE leadership** is selected still returned one item in the example.
- **Clear filter** removes the goal restriction and keeps the search and category. **Search all related** clears both restrictions, searches for the selected name, orders by relevance and starts at page one.
- The goal menu count covers all links to that goal. The library total covers all saved items. The filtered count covers matches across pages. In the API these last two values are `library_total_count` and `total_count`.
- List filters stay in List. Home, Map and Ask use their own scope. Review status never excludes a screenshot from List search.

## How hybrid search ranks results

Ordinary List queries such as `moringa dal` and factual Ask requests use **hybrid search**. Both keyword and semantic retrieval run for the same subject. A keyword hit can also benefit from a semantic match.

```text
“What recipes did I save?” → “recipes”
                               │
                 ┌─────────────┴─────────────┐
                 ▼                           ▼
      PostgreSQL full-text search     Local query embedding
      All terms, then any term        Rank by cosine similarity
                 │                           │
                 │                 Keep scores ≥ 0.50 or 0.52
                 └─────────────┬─────────────┘
                               ▼
                   Merge by screenshot ID
                   Add weighted rank scores
                               ▼
                  List filters or Ask evidence
```

1. **Extract the subject.** Lowercase the query and remove common framing words such as “what”, “my”, “saved” and “screenshots”. If nothing remains, use the original trimmed query.
2. **Find matching words.** PostgreSQL normalizes English words. The keyword list puts rows containing all searchable terms first, followed by partial matches containing any term. Within those groups it sorts by text rank, then newest import. **Exact text match** means all normalized terms matched. They may occur in different fields or in a different order.
3. **Compare meaning.** Embed the subject and compare it with each available screenshot vector. Higher cosine similarity means closer meaning in the model. Keep semantic contributions of **0.50 or higher**. Raise that cutoff to **0.52** if any keyword candidate matched all terms. A keyword hit below the cutoff keeps its keyword contribution.
4. **Combine the rankings.** Weighted reciprocal rank fusion gives each screenshot credit for its position in each list. Positions start at 1. A missing or rejected contribution is zero. The two weights apply to ranks, so a score of 0.60 does not mean 60% confidence.

```text
combined score = 0.4 / (60 + keyword rank) + 0.6 / (60 + semantic rank)
```

### Worked ranking example

Suppose screenshot A matches all the query words. The semantic cutoff becomes 0.52. The ranks and scores below are illustrative.

| Screenshot | Keyword rank | Semantic rank | Cosine similarity | Combined score | Final position |
|---|---:|---:|---:|---:|---:|
| A, all terms | 1 | 3 | 0.51 | 0.00656 | 3 |
| B, some terms and similar meaning | 2 | 2 | 0.71 | 0.01613 | 1 |
| C, similar meaning alone | — | 1 | 0.79 | 0.00984 | 2 |
| D, no matching words | — | 4 | 0.50 | — | Excluded |

B receives both contributions. A keeps only its keyword score. C outranks A because the semantic rank carries more weight. Ties use higher semantic similarity, then higher keyword score, then more recent import.

**Now apply a category filter.** Suppose B and D belong to the selected category. A and C belong elsewhere. The result is B alone. A triggered the stricter 0.52 cutoff before the category filter ran, so D already dropped out. Filtering out A does not lower the cutoff or bring D back.

**How many candidates?** Each search method requests up to `max(2 × requested results, 10)` items before merging. List requests enough results for the full library, then filters and pages them. Factual Ask requests five, so each method can supply ten candidates before the merge selects up to five screenshots.

**Reading the meter.** The hybrid card can keep its keyword label even when both methods contributed. The current meter reads `match_score`, which can contain the small fusion score or be absent on keyword-only rows. Its bar can understate a semantic match. For ranking, inspect `fusion_score`. For the actual vector comparison, inspect `semantic_score` when present. Topic cards display their own similarity values separately.

## How topic discovery works

Selecting a goal on Home starts topic discovery. List search first checks the normalized goal and project names, then recognizable acronyms in those names. An exact name takes precedence. For instance, `FDE` can identify the goal `FDE leadership`. If several names share the initials, the app searches the subject without choosing one goal's links.

MindVault explicitly recognizes FDE, F.D.E., Forward Deployed Engineer, Forward-Deployed Engineers and Forward Deployed Engineering, even without a saved goal. This spelling rule is specific to FDE. Other acronyms come from uppercase words of three to eight letters in saved goal or project names. Ordinary phrases generally go to [hybrid search](#how-hybrid-search-ranks-results).

Topic discovery compares a topic with screenshots and screenshots with one another. It uses its own ranking rules. The hybrid weights and the 0.50 / 0.52 cutoffs apply only to hybrid search.

### Direct

Keep every manually linked screenshot and every recognized topic phrase in OCR, saved title, note, tags, filename or category. Matching ignores capitalization and uses word boundaries. A screenshot qualifies even without a vector.

When OCR explicitly mentions the topic, those screenshots become the starting examples. If OCR supplies none, direct matches from links or metadata can serve as examples. When OCR examples already exist, extra metadata matches still appear and can add close neighbors at **0.68** or higher. Those extra neighbors do not start another chain.

### Related

The app compares screenshots with at least four OCR words and a usable keyword against the topic and its starting examples. It looks for distinct shared terms in a short passage, so a word repeated across a long reference sheet carries less weight.

| Comparison | Evidence that can qualify a screenshot |
|---|---|
| Against the topic name | Two shared terms in a passage, plus either similarity of at least **0.54** or coverage of at least half the topic terms |
| Against a starting example | At least **0.57** similarity and two shared terms in a passage |
| Strong meaning despite different wording | Similarity of **0.80** or higher to the topic or an example. A standout score against the topic itself can also qualify. |
| Missing vector | Four shared terms in one passage can support an example match. A one-word topic repeated in OCR can also qualify without a query score. |

For a standout topic match, the best score must reach **0.58** and beat the runner-up by **0.02** with at least three scores available. Alternatively, a score of **0.72** or higher within **0.03** of the best can qualify. These comparisons use the pool before List restrictions. A missing vector differs from a known low similarity between two indexed screenshots.

### Connected

A screenshot about deployment checks may never use the initials FDE. MindVault can reach it through a related rollout slide. It limits how far and how weakly that reasoning can travel.

1. **Check neighbors.** Start with the source examples and related results. A candidate can qualify with one link at **0.68**, one at **0.66** plus a shared source term, or links at **0.62** to two distinct originals including a starting example. All thresholds are inclusive.
2. **Check group evidence.** A borderline candidate with a map link can contribute when two distinct initial matches share the same source term with it at **0.57** or higher. A group needs two independent originals supporting the same source term. An item that depends on another member of that group cannot confirm its own group. Repeated captures count once here.
3. **Check each remaining member.** A member needs a link of at least **0.68** to one supporting original, or links of at least **0.57** to two distinct supporting originals with at least one reaching **0.62**. Sharing a map group alone is insufficient.
4. **Stop expansion.** An item that passed the first step with a strong link can lead to one more screenshot at **0.68** or higher. The app stops there.

The default order is **Direct**, **Related**, then **Connected**. Direct results have equal priority. Related results use the strongest qualifying comparison, with a bonus for distinct terms in the passage. Connected results use the similarity of the supporting link. A screenshot ID appears once, though two separate captures of the same slide may both qualify. A similarity beside a source compares that pair of screenshots. It does not measure the probability that the screenshot is relevant to FDE.

## How suggestions change over time

Home computes **Suggestions** separately from **All related**. A specific focus can surface a different set of screenshots. Taking the first three topic results would miss the effects of timing and feedback.

| Step | Decision |
|---|---|
| Choose candidates | Consider unassigned screenshots and those linked to this goal. Require at least four OCR words and two useful terms. Skip items filed elsewhere. |
| Use examples | Linked screenshots can guide matching immediately, even while too recent to resurface. An **Off topic** rating disqualifies an example. |
| Apply focus | With a focus, the query vector combines goal name and focus. Word matching uses the focus. Below **0.56** similarity to that query, an unlinked screenshot must match the focus on its own. |
| Apply timing | Newly linked items wait seven days before a revisit. If the link date is unknown, use the import date. **Snooze 7 days** pauses that suggestion. |
| Avoid repetition | Suppress repeated OCR captures of hidden items, favor familiar originals and avoid selecting near-identical cards together. |
| Apply feedback | **Off topic** and **Applied** remove that item from Suggestions for this goal. Close examples can adjust other eligible results. |
| Choose cards | Return up to three. Reserve at most one place for an eligible revisit, then fill the remaining places with fresh items. Fewer than three may qualify. |

A suggestion counts as shown when at least 40% of its card is visible for 700 milliseconds in an active tab. It can stay available for the first 24 hours. It then rests until day seven of that display cycle. A screenshot first shown at least a week ago can return as **Worth revisiting**.

### How feedback affects ranking

Feedback and timers are stored per screenshot and goal on the Mac. Both tabs accept feedback. My library also shows feedback controls when a topic search identifies one goal. The owner can rate a screenshot filed elsewhere. Only explicit link actions or editing the screenshot change where it is filed. Browsing **All related** starts no reminder timer. Open **Your feedback and snoozes** to undo a choice.

1. Check relevance, eligibility and duplicate rules first. A rating cannot admit an unrelated result. Only neighbors with similarity **above 0.62** can influence the order.
2. Find the closest positive example (**Useful** or **Applied**) and the closest negative example (**Off topic**) for the goal. A rating takes precedence over Applied on the same item. Use 0.62 for a missing side. Multiply the positive minus negative similarity by 0.3, then limit the adjustment to **−0.06 through +0.06**. Equal strengths cancel.
3. If neither side has an explicit example, a screenshot opened at least twice in this goal can help. Use 0.05 times its closest similarity above 0.62, capped at **+0.01**. A single open carries no ranking bonus. A thumbnail or a scroll never creates a rating.
4. When a preference changes a suggestion’s score, the card explains the direction and links to the example. The model weights stay unchanged.

For example, a candidate near a Useful example at 0.82 and an Off topic example at 0.72 gains `0.3 × (0.82 − 0.72) = 0.03`. If the only evidence were a repeatedly opened neighbor at 0.82, it would gain 0.01. These are ranking adjustments. Neither is a confidence percentage.

## How the daily briefing works

Home uses saved text and vectors, with no new model request. The Mac’s calendar sets the day. On the first visit with eligible items, the API records up to one pick of each kind in order. At least four OCR words and two useful terms are required. Notes, reviews and goal links are optional.

| Card | Selection rule |
|---|---|
| Worth revisiting | At least seven days since the most recent import, recorded open or goal link. Older idle items get priority, with the age contribution capped at 120 days. |
| For a goal | Identify the subject or focus in an unfiled screenshot, compare it with a linked example, or bring back an idle link. A comparison can qualify at 0.57 with two terms in one passage, or at 0.80 by meaning alone. Exclude items marked Off topic or Applied for that goal. |
| Possible connection | Require two distinct captures. Compare stored vectors. Require two shared terms at 0.62 similarity, one at 0.68, or semantic similarity alone at 0.80. Show both originals. |

**Timing.** A new selection skips items shown as a suggestion or briefing in the past week, active snoozes, items retired from the briefing, and near-duplicates of these. An original opened in the past day can help explain another item without becoming a primary reminder. No two selected cards reuse the same or near-identical sources. Some days fewer than three cards qualify.

**Feedback.** The briefing uses the same bounded adjustment with briefing ratings, Applied and library-wide open counts. A Useful rating also adds 0.04 to the rated item’s own score. Off topic and Applied remove that item from the briefing until reversed. Goal-specific ratings remain scoped to that goal. A goal snooze pauses the screenshot in the briefing too.

**Reopening Home.** Both devices reuse the day’s selected IDs. Each refresh rechecks current text, source availability, goal context and hidden states. A card can disappear after an edit or feedback. A visible card stays available that day. Only the main screenshot counts as shown after the same 40% visibility and 700 ms active-tab test. A new day is evaluated on Home, including on tab return. There is no background delivery.

See [Analytics and history](README.md#library-analytics-and-history) to see the counts, pause recording or clear history. The [architecture guide](architecture.md#what-persists) describes the underlying records.

## How the map and Home topics differ

The map uses stored screenshot vectors and starts at **0.62** similarity. A screenshot without a vector still has a dot. Moving **Minimum similarity** narrows visible connections and the selected screenshot's list of up to five neighbors. It leaves the underlying groups, List search and Suggestions unchanged.

The map groups repeat captures when vector similarity reaches **0.84** and at least 68% of adjacent word pairs overlap by the Dice measure, with at least eight distinct pairs on each side. It merges groups only when at least half the cross-group pairs have links and one member connects to all the others. A single weak connection between two groups generally cannot merge them.

**Topics worth revisiting** ranks groups by how closely their members connect, with a small bonus for more distinct originals. It starts with five groups that have distinct examples and have not been dismissed. **Show all … topics** reveals the rest of those eligible groups. Expand a group for all its originals and open **Versions** for repeat captures. Dismissing a Home topic leaves its screenshots available to the map, search and theme questions.

## How Ask chooses evidence

Ask checks for a whole-library overview first, then a request to browse screenshots. Other questions use retrieval-augmented generation (RAG), where the app retrieves saved passages before asking the local model to answer.

| Try asking | What happens |
|---|---|
| “What themes appear across my library?” | Read the topic map, report indexing coverage, rank groups by distinct originals and show up to three with two evidence excerpts each. Local chat can explain each pair. If that explanation fails verification, use the map summary. |
| “Show me all screenshots related to FDE” | Run the same unfiltered List search for `FDE`. Return the count and a button to open all matches when available. A connection does not become a citation. |
| “What recipes did I save?” | Run hybrid search. Return list entries traceable to the retrieved passages. The five-screenshot retrieval limit can leave out other saved recipes. |
| “How long should I cook the dal?” | Run hybrid search, locate supporting statements and check the answer against the subject and value in context. |
| “Why did I save this recipe?” | Only a saved note can supply the reason. Naming a specific screenshot helps MindVault identify a unique note. |

The app recognizes these requests through wording patterns. For a broad inventory, use **Show me all screenshots related to …**. A question asking for a fact about FDE still follows the factual path.

### From candidate to citation

1. Hybrid search returns at most five screenshots. A screenshot's rank alone cannot establish an answer.
2. Keep OCR up to 1,800 characters together. For longer text, choose up to three passages of at most 600 characters each. Prefer distinctive question terms and nearby context. With no word overlap, sample across the text. These passages are selected at question time.
3. Keep notes and linked goals separately labeled. The local chat model proposes answer text. The app checks that each phrase exists in a saved statement, allowing differences such as line wrapping.
4. Lists use the matched quotations. Specific facts undergo a further support check. For values such as dates, quantities and times, this can include subject, unit and event checks followed by a separate read of the evidence.
5. Render only the sources used by accepted statements. An answer citing `[2]` can have a single source card numbered `[2]` because the number records its original retrieval position.

If no statement supports the answer, Ask can decline to answer even when search found related material. If local chat fails or its reply cannot be parsed, Ask can show one labeled passage when at least half the question's content terms overlap. That passage is for manual review.

## When a screenshot seems to be missing

| Symptom | What to check |
|---|---|
| Only one linked result | Choose **Search all related**. Check **All categories** and **All goals and projects**. |
| A screenshot appears in List but has few connections | Open **Review screenshot** or **Edit details**. Check the extracted text against the original. Use **Retry local OCR** if it is empty, or correct the text and save. |
| Keyword matches work but meaning-based matches are missing | Check the local embedding model. With readable text and a missing vector, use **Retry local semantic indexing**. Previously stored vectors can still connect screenshots while a new query embedding is unavailable. |
| The right result is far down the list | Select **Most relevant** and check the page count. A date or title sort replaces relevance order. |
| Home is quiet | Open **All related** and inspect **Your feedback and snoozes** and **Briefing feedback and snoozes**. Recent imports may need time to qualify as revisits. A reminder can rest while the screenshot remains searchable. |
| Ask gives no supported answer | Browse the topic, open the source, and check whether the requested fact is actually readable. A related screenshot may lack the exact value. |

## Implementation reference

| Responsibility | Where to check |
|---|---|
| Request routing and filter order | [FastAPI routes](api/app/main.py) — `list_asset_page` and `ask_mindvault`. The UI sends `sort_by=relevance` when searching. The raw `/api/assets` default is newest and `/api/search` defaults to relevance. |
| Indexes and hybrid ranking | [Database initialization](api/app/database.py), [retrieval services](api/app/services.py) and [query and passage handling](api/app/passages.py) |
| Topic rules and timed recommendations | [Topic search](api/app/topic_search.py), [suggestions](api/app/recommendations.py) and [map construction](api/app/topics.py) |
| Daily selection, learning and counts | [Briefing](api/app/briefing.py), [local activity](api/app/activity.py), [analytics](api/app/analytics.py) and [visibility timer](web/src/useCardVisibility.js) |
| Answers and citations | [Ask](api/app/ask.py), [quotations](api/app/grounding.py), [fact checks](api/app/fact_verifier.py), [theme detection](api/app/theme_intent.py) and [theme answers](api/app/theme_answer.py) |
| Visible filters, match labels and timers | [App](web/src/App.jsx), [goal views](web/src/GoalSuggestions.jsx), [topic cards](web/src/TopicCards.jsx) and [map](web/src/LibraryMap.jsx) |

To check behavior after a change, run `.venv/bin/python -m unittest discover -s tests -v` from `next/api/`. The [hybrid ranking cases](api/tests/test_services.py), [topic and filter cases](api/tests/test_topic_search.py) and [feedback cases](api/tests/test_recommendations.py) use test examples. See the [app guide](README.md#tests-and-build) for the separate local model evaluations.
