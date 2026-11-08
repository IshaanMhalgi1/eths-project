# ETHS Project Context — Full History for Paper Writeup

**Purpose of this file**: A complete, self-contained record of the ETHS project — architecture,
debugging history, validated findings, and open items — so this context can be handed to any
AI assistant (or read by a human) to pick up work, including drafting the paper writeup,
without needing the original conversation history.

---

## 0. Current Status (read this first)

> ### 🚨 MOST IMPORTANT CORRECTION (2026-09-28) — the corpus is 70 years, not 100
>
> **The expanded corpus spans 1800–1869, not 1800–1900.** No document dated 1870 or
> later was ever indexed. Every "100-year" / "1800–1900" claim previously made in this
> project was wrong.
>
> **Cause**: `preprocessing/preprocess_expanded.py` iterated decades in ascending order and
> applied a single global cap (`if len(all_chunks) >= MAX_CHUNKS: break`). The corpus filled
> during the 1860s, the break fired, and the 1870s–1920s were never built. The per-decade
> balancing computed immediately before that statement was discarded by it. The build's
> coverage check iterated only decades *present in its output*, so a decade with zero
> documents could never be reported as missing — the build reported success while dropping
> 62% of in-range material.
>
> The source data was never the constraint: `Bhawna/ChroniclingAmericaQA` contains **273,010
> documents dated 1870+**, of which 58,998 are from the 1870s alone — more than the entire
> built corpus of 49,933.
>
> **Root cause fixed; corpus NOT rebuilt.** The build script now enforces a per-decade chunk
> budget instead of a global break, scales targets to fit `max_chunks`, and validates coverage
> against *expected* decades, aborting rather than writing a short corpus. A dry run of the
> fixed allocation gives all seven in-range decades a non-zero budget (6.0%–13.8% each).
> `configs/config.yaml` `corpus_end_year` corrected 1900 → 1870 (exclusive bound = 1800–1869
> inclusive); `evaluation/check_timeline.py` now reports "config matches data exactly".
>
> **Full analysis: `CORPUS_COVERAGE_FINDINGS.md`.**
>
> ### ⚠️ READ THIS BEFORE CITING ANY METRIC IN THIS PROJECT
>
> **Recall@10/MRR throughout this project is a floor, since qrels cannot credit
> a document beyond rank 5 for any method.** The ground truth returns exactly 5
> relevant documents per query — a top-5 cut of a term-overlap ranking, not a
> complete relevance judgment. Any truly relevant document outside that cut is
> invisible to the metrics. All absolute recall and MRR figures in Sections 1–4
> are therefore **lower bounds**, and the truncation is *anti-correlated with
> depth-sensitive reranking*, which bears hardest on the temporal-reranking
> finding. See §4 for the full statement and the fix.
>
> **The temporal gain is attributable to date alignment, not temporal reasoning.**
> `TemporalOnly` — which is **content-blind**, taking the BM25 candidate pool and sorting
> purely by publication year — scores *exactly* the same as the best combined ranker
> (MRR 0.491, top-10 identical on 74/88 queries). A ranker that never examines what a query
> is about matches the best content+time ranker exactly. The qrels are decade-aligned with
> their queries by construction, so this instrument cannot separate genuine temporal
> relevance from ground-truth date alignment. **Any citation of the temporal gain must carry
> this caveat.**
>
> **CORRECTED 2026-09-28 (twice over) — the significance analysis is now run on
> distinct *systems*, not ranker labels, with clustered sensitivity.**
>
> *First correction:* 95% CI overlap is invalid for this paired design (every
> ranker sees the same query set) and was suppressing real effects. Replaced
> with a **paired bootstrap on per-query differences** (50,000 resamples).
>
> *Second correction:* testing 45 ranker pairs was testing **duplicate
> behaviour**. The 10 rankers were grouped into **behavioural equivalence
> classes** — identical ranked top-50 on every scored query *and* identical
> per-query metrics (`evaluation/equivalence_classes.py`): **6 classes on the
> expanded corpus, 8 on the small**. Bonferroni is applied over C(k,2) class
> contrasts (expanded α = 0.05/15; small α = 0.05/28), not 45 label pairs.
>
> The class structure is itself a finding: `BM25`, `Hybrid`, `Hybrid+Metadata`
> and `MetadataOnly` all return **byte-identical top-50 on 88/88 queries** and
> are one system (α=1.0 makes Hybrid pure BM25; metadata is inert). Likewise
> `BM25+Temporal ≡ Hybrid+Temporal`. **`TemporalOnly`, however, is behaviourally
> distinct** — the earlier "all three converge / are functionally equivalent"
> claim is **withdrawn**; they are metrically indistinguishable (Δ=0.0000)
> without being behaviourally identical.
>
> **The old claim "only one finding survives: Dense is worse than everything" is
> withdrawn.** At class level, **14 of 15 expanded contrasts survive** the query
> bootstrap and 5 of those 14 do not involve Dense.
>
> **The headline temporal effect is now quantified with a CI, not a p-value:**
> {BM25+Temporal, Hybrid+Temporal} > {BM25, Hybrid, Hybrid+Metadata, MetadataOnly}
> by **+0.0977 Recall@10, 95% decade-cluster CI [+0.067, +0.138]**, confirmed by
> the query bootstrap, the cluster bootstrap, **and** a paired sign test.
>
> **The content-blind caveat is unaffected and now sharper.** `TemporalOnly` —
> which never reads the query text — is in the winning class and beats the BM25
> family by the *same* +0.0977 with the *same* confidence interval. A larger,
> more significant margin is easier to explain as ground-truth date alignment,
> not harder. **Significance improved; validity did not.** Note that clustering
> by decade does **not** fix this: the date-alignment confound acts *within*
> every decade, so robustness to resampling decades is not validity against a
> biased reference.
>
> **Six expanded contrasts are flagged as not established** because they fail at
> least one robustness check (sign test or cluster bootstrap) — see
> `ABLATION_MATRIX_REPORT_V3.md`. The **small corpus cannot support any
> cluster-robust claim**: its queries form only 3 decade clusters, one with a
> single query, so its cluster bootstrap is degenerate by construction.
>
> Two further status corrections in §4: the human qrels are now **single-rater
> with no reliability estimate** (`cohen_kappa: null`), and the main evaluation
> pipeline is **confirmed clean** of the raw-score-merge bug by AST audit.
>
> **UPDATE (2026-10-14)**: The v3 double-annotation round is now complete
> (22 queries, 490 judgments per annotator, κ = 0.257). Protocol deviations
> were identified and documented in `DOUBLE_ANNOTATION_PREP.md` §0. The human
> qrels now carry a real (weak) reliability estimate rather than κ = null,
> but the weak agreement means all human-qrels-driven claims must carry the
> κ = 0.257 caveat. See §0 block above and §4 in this file for details.

**Done and validated**: everything in Sections 1–4 below — system architecture, the full
ranker debugging history, corpus expansion (now correctly scoped to 1800–1869), the
temporal-reranking finding (now claim-narrowed — see below), the vocabulary-drift null result,
and the full ablation matrix (v3, Bonferroni-corrected, n=88). The UI work (Priority 3 —
Google-style snippet linking, cross-ID canonicalization) is complete and was verified live by
the user directly.

**Also complete (2026-09-27/28)**: the **visual redesign and timeline visualization** that
Section 5 previously listed as "not started". Server-side year filtering across BM25, dense and
hybrid retrieval; cache isolation for filtered queries; explicit selected ranges driving
temporal scoring; `/search` and `/overview` year-range support; a
`GET /corpus/decade-density` endpoint; **partial-decade flags** so gaps are never presented as
measured emptiness; a dual-track result/corpus timeline with drag range selection, decade
selection, tooltips, result focus, mobile layout and reduced-motion support. Timeline
honesty/UI checks 35/35, backend tests 19/19, frontend build passing. Verified live by the user;
Windows client-area animation had to be enabled for the UI to render correctly.

**Also complete (2026-10-06 to 2026-10-14)**: the **v3 double-annotation round** — 23 queries
built (22 analyzed after excluding q21), 490 judgments per annotator, κ = 0.257 (weak). Protocol
deviations and full results are documented in `DOUBLE_ANNOTATION_PREP.md` §0 and §8. The v3 qrels
outputs (`qrels_human_annotated_v2.json`, audit, agreement-only variants) are committed.

**Claims narrowed since the last update of this file** (full detail in the linked reports):
- The **"temporal reranking flips from net-negative on 10-year to positive on 100-year"**
  finding **does not reproduce**. Re-measured, temporal is positive on *both* corpora. The
  original 10-year negative was a **stale-baseline error**: it compared post-standardisation
  figures against a Hybrid MRR of 0.412 measured at an abandoned `fetch_size=20`, when the
  contemporaneous table already showed Hybrid at 0.249 and temporal at 0.290 — *ahead*. It was
  not the BM25/temporal score-scaling bug, which affects a different ranker.
- **"Temporal reranking is strongly positive"** is **withdrawn**. Over a genuine hybrid base
  the gain is +0.120 Recall@10 / +0.178 MRR (p < 0.00004, survives Bonferroni α = 0.000556),
  but against BM25 it is +0.056 MRR at p = 0.20 — it *ties* BM25, it does not beat it.
- The expanded-corpus **"Hybrid" ranker is pure BM25** (α = 1.0), verified behaviourally as
  identical top-50 output on 88/88 queries. The RRF sweep selected *no dense contribution*, so
  hybrid fusion is effectively **untested** on this corpus.

**Completed (with protocol deviations)**: the non-lexical (human-annotated)
qrels task — **v3 double-annotation round** (2026-10-06 to 2026-10-14). Both
annotators labeled 23 queries (22 analyzed after excluding q21; 490 judgments
per annotator). The actual query set differs from the original 10-query proposal
in `DOUBLE_ANNOTATION_PREP.md` — only 6 of the originally proposed 23 queries
appear in the implemented set. Protocol deviations are documented in §0 of
`DOUBLE_ANNOTATION_PREP.md`:

- **q21 included despite being calibration-only**: The proposal designated q21 as
  calibration-only and required a Step 0 calibration pass. Neither happened — q21
  was included in the pool and labeled by both annotators, then excluded
  post-hoc. All v3 analysis files have been corrected to remove it and
  recompute metrics without it.
- **No Step 0 calibration performed**: Both annotators entered production labeling
  without a calibration pass to verify guideline interpretation.
- **No-date controls are all explicit-year**: The 5 "no-date control" queries
  (q67, q73, q75, q76, q79) all contain year strings in their query text — no
  genuine `temporal_type: none` controls exist beyond q1 and q25.
- **No date-trap augmentation**: The proposal described adding trap candidates
  from adjacent decades; this was not implemented.

**v3 agreement results** (excluding q21; 22 queries, 490 judgments):
- Unweighted Cohen's κ = 0.257 (weak; below the 0.60 moderate-agreement threshold)
- Linear-weighted κ = 0.289, 95% CI [0.151, 0.398] (clustered bootstrap, 20k resamples)
- PABAK = 0.278
- Stuart-Maxwell χ² = 11.20, p = 0.003702 (systematic marginal bias)
- 51.5% exact agreement, 79.9% adjacent agreement, 20.1% maximal disagreement (0↔2)
- A2 was systematically more generous than A1

**v3 qrels outputs**:
- `data/qrels_human_annotated_v2.json` — mean-merged qrels (490 judgments, κ=0.257)
- `data/qrels_human_annotated_v2_audit.json` — per-judgment audit trail
- `data/qrels_human_annotated_v3_agree_strict.json` — 261 judgments (strict agreement)
- `data/qrels_human_annotated_v3_agree_adjacent.json` — 405 judgments (adjacent agreement)
- `evaluation/annotation_history_audit_v3.json` — full audit (κ, PABAK, Stuart-Maxwell, confusion matrix)

**Key implication**: With κ = 0.257, the human qrels provide a non-lexical ground truth
with **weak reliability**. The headline ablation findings (n=88, term-overlap qrels) are
supported by class-level significance, not by these human qrels. The human qrels serve
as a directional check, not a confirmatory instrument. All citations should carry the
weak-agreement caveat.

**Along the way this surfaced the truncation finding now stated as the headline
limitation**: the term-overlap reference is a top-5 cut, not a complete judgment.

**Completed (2026-09-28)**: the query-set corrections below were applied and all
metrics regenerated. The v3 double-annotation round is complete; see the
"Completed (with protocol deviations)" block above for results and caveats.

**Not yet started**: the corpus rebuild to full 1800–1900 coverage, the paper
writeup itself, and the larger deferred items (LTR, provenance scoring, external user study).

**Recommended next steps, in order**:
1. **Rebuild the corpus to cover 1870–1900.** The build is already fixed and the source has
   273,000 omitted documents. At the existing `max_chunks: 50000` the corrected allocation
   covers all ten decades at the same artifact size; a fuller rebuild gives unthinned coverage
   at ~3.3 GB. Until this happens, no cross-century temporal claim is testable, and the
   "70-year" framing stands.
2. **Fix the temporal score scaling.** Re-derive per-base constants and re-run the β sweep, so
   the base retriever participates instead of being a tiebreaker. Recall is currently *flat*
   from β = 0.5 through β = 1.0 — the signature of a swamped base.
3. **Investigate dense retrieval.** Verified functional, yet Recall@10 is 0.070 against BM25's
   0.275, and at α = 0.5 it degrades the hybrid base by 0.121 MRR. Cause unestablished.
4. **Begin the paper writeup in parallel** — it doesn't need to wait, and it can be structured
   around what's already validated (Sections 1–4) with the qrels-bias and date-alignment
   caveats stated as limitations. The human qrels round is complete (κ=0.257, weak agreement;
   see §0 above for the full audit and protocol-deviation record).

---

## 1. What ETHS Is

**ETHS = Explainable Temporal Historical Search.** A retrieval system for historical (19th-
century US) newspaper text, combining lexical search, dense semantic search, temporal
reasoning, and metadata filtering, with a UI that shows *why* each result ranked where it did.

### Architecture
- **Infrastructure**: OpenSearch (single datastore for BM25 + k-NN dense vectors + metadata
  filtering), FastAPI backend, React + TypeScript frontend
- **Dataset**: ChroniclingAmericaQA (US newspapers), originally 1800–1810 (~2,000 chunks),
  later expanded to 1800–1869 (~50,000 chunks; decade-stratified in intent, but only
  1800s–1860s were actually built — see Phase C correction)
- **Retrieval components**:
  - BM25 (lexical baseline)
  - Dense (semantic baseline, `all-MiniLM-L6-v2`, 384-dim embeddings, k-NN)
  - Hybrid (RRF — Reciprocal Rank Fusion — of BM25 + Dense; originally min-max fusion,
    replaced with RRF after min-max was found unstable across different fetch sizes)
  - Temporal Ranker (`temporal/temporal_parser.py` extracts explicit years/ranges/before-after from
    queries; `temporal/period_gazetteer.json` has 8 hardcoded US historical periods; temporal score
    blended in)
  - Metadata Ranker (period/location boost — implemented but **non-discriminative in
    practice**, since the corpus's `historical_period`/`location` fields are unpopulated;
    contributes a constant neutral score)
  - Final Ranker: weighted blend of Hybrid + Temporal + Metadata
- **Explainability**: `/explain` endpoint shows per-result feature breakdown (BM25/Dense/
  Temporal/Metadata contributions); UI shows "not distinguishing" instead of false precision
  when a component's score doesn't discriminate between candidates
- **API/Frontend**: `/search`, `/explain`, `/document/{parent_doc_id}` (Google-style snippet-
  to-source-document linking, added in Priority 3 — see below)
- **Temporal filtering and timeline (2026-09-27)**: `/search` and `/overview` accept an
  explicit `year_start`/`year_end` range, applied **server-side** to BM25, dense and hybrid
  retrieval, with **cache isolation** so a filtered query cannot contaminate an unfiltered one
  and vice versa. The selected range also drives temporal scoring, not just post-hoc filtering.
  `GET /corpus/decade-density?corpus=expanded|small` returns per-decade document counts from a
  lazily loaded artifact (`api/corpus_stats.py`, `data/corpus_decade_density.json`), with
  **partial-decade flags** so the UI never presents an unmeasured band as measured emptiness.
  The frontend renders this as a dual-track timeline (`frontend/src/Timeline.jsx`). See Phase G.

---

## 2. Chronology of Major Work

### Phase A — Original build (pre-conversation)
Steps 1–15 of the original roadmap: setup, dataset, preprocessing, BM25, dense, hybrid,
temporal parsing, gazetteer, temporal ranking, metadata ranking, final ranker, explainability,
API, frontend, evaluation writeup. Documented in the original `eths-project-status.md`.

**Bugs already found and fixed before this conversation began** (11 total, see original status
doc for full list) — notably:
- Circular ground truth qrels (seeded from BM25's own results) — found and fixed twice, since
  even the "independent" term-overlap qrels were still lexically biased against Dense
  retrieval
- RRF replacing min-max hybrid fusion (min-max was unstable across fetch sizes)
- Duplicate results from reprinted newspaper ads sharing identical text but different
  `parent_doc_id`s
- P@10 formula bug (was computing same as Recall@10)

### Phase B — Ranker investigation (this conversation, ~5 rounds)
Triggered by: Final Ranker's metrics being suspiciously identical to Temporal Ranker's, despite
nominally different blend weights.

1. **Round 1 — Scale mismatch diagnosis**: Temporal's raw score variance was ~50x larger than
   BM25/Dense/Hybrid's. Min-max normalization per-query gave equal dynamic range to every
   component regardless of real discriminative power, so Temporal numerically dominated the
   blend whenever it varied. **Fix**: global z-score normalization (using corpus-wide stats).
2. **Round 2 — Architecture clarification**: The original "0.3/0.3/0.3/0.1" weight table (BM25,
   Dense, Temporal, Metadata treated as 4 separate inputs) was itself a bug — BM25/Dense were
   being re-extracted from the already-fused Hybrid RRF score and redundantly re-normalized.
   Corrected to the documented split: Hybrid=0.7, Temporal=0.2, Metadata=0.1.
3. **Round 3 — Still broken**: Even after the z-score fix, Final Ranker's MRR barely moved
   despite Hybrid's weight going up to 0.7. Root cause: **RRF fetch-size instability** — each
   ranker (`temporal_ranker.py`, `ranker.py`) was independently calling
   `search_hybrid(query, size=size*5)`, creating **different candidate pools** with different
   RRF scores for the same documents at different pool sizes.
4. **Round 4 — Wiring fix**: Created `ranking/shared_hybrid.py` — a single shared hybrid
   candidate pool (fixed size, initially 200, later standardized to 50) used by all rankers,
   with caching to avoid re-fetching. This resolved the instability.
5. **Round 5 — Standardization**: Found that `metrics.py`, `bootstrap_significance.py`, and
   `grid_search.py` were *still* using different fetch sizes from each other and from the live
   pipeline. Standardized all three to `SHARED_FETCH_SIZE = 50`. Once standardized, all three
   eval paths agreed on Hybrid's MRR/Recall for the first time.

**Result of this investigation on the small (1800–1810) corpus**: Hybrid alone (MRR 0.412)
beat every configuration that included temporal weighting (MRR ~0.28–0.29) — replicated
across three independent bug fixes. Confirmed the grid search had never tested β=0 (no
temporal weight) as a baseline — once added, β=0 (pure Hybrid, MRR 0.244 in the *old*,
still-buggy grid search harness) vs β>0 (MRR ~0.28) suggested temporal helped, but this
conflicted with the *live pipeline* number (0.412) for the same β=0 case — which led to
discovering the eval-path fetch-size divergence above (round 5).

**A further discovery during this phase**: once all eval paths agreed (fetch_size=50), it was
found that **Hybrid (RRF) itself scored below BM25 alone** (MRR 0.249 vs 0.399) — the opposite
of every earlier table. Investigated and found to be a **real** effect at the specific
untested RRF configuration in use (k=60, α=0.5): Dense is weak on this corpus, and RRF score
compression at fetch_size=50 dilutes BM25's stronger raw signal. This was explicitly
**caveated, not fully resolved** — no k/α sweep was run on the small corpus at the time (later
closed in Phase D, see below).

### Phase C — Corpus expansion (1800–1810 → 1800–1869)

> **CORRECTION (2026-09-28).** This phase was originally documented as expanding to
> **1800–1900 (100 years)**. It did not. The build produced a corpus spanning
> **1800–1869 (70 years)**; no document dated 1870 or later was ever indexed.
>
> **Root cause**: `preprocessing/preprocess_expanded.py` iterated decades in
> ascending order and applied a single global cap
> (`if len(all_chunks) >= MAX_CHUNKS: break`). The corpus filled during the 1860s,
> the break fired, and the 1870s–1920s were never built. The per-decade balancing
> computed just beforehand was discarded by that one statement. The build's
> coverage check iterated only decades present in its output, so a decade with
> zero documents could never be reported as missing — the build reported success.
>
> The source data was never the constraint. `Bhawna/ChroniclingAmericaQA`
> contains **273,010 documents dated 1870+** (58,998 in the 1870s alone, more
> than the entire built corpus of 49,933).
>
> **Fixed, not rebuilt.** The build script now enforces a per-decade chunk budget
> instead of a global break, scales targets to fit `max_chunks`, and validates
> coverage against *expected* decades, aborting rather than writing a short
> corpus. `configs/config.yaml` `corpus_end_year` corrected 1900 → 1870
> (exclusive bound, i.e. 1800–1869 inclusive). Full analysis:
> `CORPUS_COVERAGE_FINDINGS.md`.

Expanded to 50,000 chunks intended as decade-stratified (7–23% per decade). **In
practice only seven decades (1800s–1860s) were populated**, and the observed
distribution is front-loaded: 1800s 3,543 (7.1%), 1810s 4,016 (8.0%), 1820s
6,000 (12.0%), 1830s 8,288 (16.6%), 1840s 9,900 (19.8%), 1850s–1860s making up
the remainder. The "all decades ≥5% of corpus" claim in earlier reports was
measuring only decades that existed; the 1870s–1890s were **unmeasured, not
measured at zero**.

Re-validated dedup (0 chunk-ID dupes, 25 parent-doc-ID same-year dupes, 11,416 full-text
same-decade dupes on first pass; later found to be ~11,399 duplicate groups / 21,934 IDs in
total across the full corpus during Priority 3 work). New qrels built via independent
term-overlap matching (110 queries generated, 88 with resolvable relevant docs), explicitly
avoiding retriever circularity — but this method was later
reconfirmed to still carry **lexical bias favoring BM25** (same category of bias as bug found
twice on the original corpus).

**Headline finding (re-measured 2026-09-28, n=88, α=0.5 hybrid base)**: Temporal
reranking improves its own base substantially — **+0.120 Recall@10, +0.178 MRR, both
p<0.001** on the expanded corpus — but **does not significantly beat BM25** (−0.005
Recall@10, p=0.87; +0.056 MRR, p=0.20). It ties BM25.

**The previously reported direction flip does not reproduce.** Earlier versions
claimed temporal reranking was net-negative on the 10-year corpus and positive on
the 100-year corpus. Re-measured on corrected data, temporal reranking is
**positive on both**. The 10-year negative came from a **stale baseline**, not a
scaling bug: the 0.412 Hybrid MRR it was compared against was measured at
`fetch_size=20`, later abandoned, whereas the contemporaneous table showed Hybrid
at 0.249 and temporal at 0.290 — already ahead. Corpus span modulates
the *magnitude* of the temporal gain, not its sign. See
`TEMPORAL_RERANKING_FINDING_REPORT.md` for the full corrected writeup, including:
- RRF k/α sweep (k∈{10,20,40,60,80,100}, α∈[0,1]) on the expanded corpus: **no configuration
  beat BM25** — BM25 dominance over Hybrid held throughout the sweep space, not just at the
  original untested (k=60, α=0.5) point. The sweep selected **α=1.0**, i.e. *no dense
  contribution at all*; the ablation matrix's "Hybrid" row is therefore pure BM25, verified
  behaviourally as identical top-50 output on 88/88 queries.
- Beta grid to β=1.0: optimum at β=0.5, then **flat** — recall identical at β=0.5, 0.7 and
  1.0. The plateau is the signature of the base retriever ceasing to influence the
  ordering (see `AUDIT_RAW_SCORE_MERGE.md`), not a genuine optimum.
- Paired bootstrap on n=88 (10,000 resamples): Temporal(β=0.5) > Hybrid(α=0.5) is
  significant (p<0.001 both metrics); BM25 > Hybrid(α=0.5) is significant; BM25 vs
  Temporal(β=0.5) is NOT significant (they match).

### Phase D — Vocabulary drift experiment (null result)
**Hypothesis tested**: Does query vocabulary from one decade retrieve better against documents
from a different decade (i.e., does historical language change affect retrieval)?

**First pass**: Found "zero recall" uniformly across BM25/Dense/Hybrid for same-decade
restriction — investigated and found to be a shared bug (`publication_year` field not being
returned by any search function). Fixed.

**After the fix**, apparent cross-decade differences were investigated and found to be **fully
explained by mechanical artifacts**, not vocabulary drift:
1. **Pool-size reduction**: when qrels are decade-aligned with the query (true for
   1820s–1860s, 90–100% alignment), restricting candidates to that decade mechanically
   improves recall by shrinking the candidate pool around a guaranteed-present relevant doc —
   nothing to do with vocabulary.
2. **Qrels misalignment**: for 1800s queries, 2 of 12 ("after 1805", "since 1802" — imprecise
   temporal-parser extraction feeding into term-overlap qrels construction) had their
   "relevant" documents land in later decades (1820s/1850s/1860s) due to lexical matches on
   the words "after"/"since" themselves, not genuine topical relevance. Directly confirmed via
   document-level inspection (see `VOCABULARY_DRIFT_NULL_RESULT.md` for exact doc IDs/years/
   reasons).

**Conclusion**: No evidence of genuine vocabulary drift; the experiment design conflated
temporal-parser imprecision, term-overlap qrels lexical bias, and pool-size mechanics.
**Explicitly not folded into the temporal-reranking report** to preserve that report's
credibility. A proper redesign (human-annotated qrels, temporal-marker-free queries,
cross-decade semantic equivalence testing) is documented as a separate backlog item:
`BACKLOG_VOCAB_DRIFT_GENUINE_TEST.md`.

### Phase E — Priority 3: UI improvements
Implemented Google-style snippet-to-source-document linking:
- `GET /document/{parent_doc_id}` endpoint, canonicalizing duplicate reprints (11,399 groups /
  21,934 IDs) — **cross-ID canonicalization**, not just same-ID consistency. Verified with a
  concrete example: `train_2821`/`train_2822` (and `train_465`/`train_470`) both resolve to
  the same canonical content, with an `is_canonical` flag distinguishing which ID is
  canonical.
- Frontend: clickable snippets, `react-router-dom` routing, matched chunk highlighted and
  auto-scrolled into view, search state persisted in URL (`?q=...&explain=...`) with working
  browser back/forward — confirmed to be pure frontend routing, no changes to `/search` or
  `/explain` response shapes.
- Document view shows cleaned/indexed text (not raw OCR or scanned images — noted as a
  possible future enhancement).
- Verified end-to-end live by the user directly (not just by Antigravity's self-report).

### Phase F — Full ablation matrix
Two attempts; **v1 was fully discarded as invalid**, v2 is the validated final version.

**v1 (discarded)**: Small-corpus evaluations were accidentally querying the full 50,000-chunk
expanded index (no year-scoped filtering) — confirmed via identical-to-3-decimal-place results
between the nominal "small" and "expanded" corpus rows for every BM25/Dense-based ranker. Also
used a 90-query qrels set reused from the expanded corpus without validating that queries had
resolvable relevant documents within 1800–1810 (70/90 didn't). Also included a spot-check
showing `TemporalOnly` (a ranker with zero topical signal, pure date-overlap ranking) returning
completely non-topical top-1 results (e.g., "War of 1812 navy battles" → an oak timber sale
notice from 1812) — a clean illustration of qrels date-alignment inflating apparent "temporal
signal strength" without real relevance.

**v2 (validated, final)**:
- Built a genuinely separate OpenSearch index for the small corpus (`ethsearch_chunks_small`,
  3,543 chunks — this is the *decade slice* of the expanded corpus, not the original
  ~2,000-chunk corpus; the discrepancy was explained and accepted).
- Reused the **original, previously-validated 20-query small-corpus qrels** (19 valid after
  removing one query whose only relevant docs were in 1810, outside the strict 1800–1809
  range) rather than deriving a new subset from the expanded qrels.
- Explicit "identical-to-3-decimals" sanity check built into the eval script and reported
  as PASS/FAIL for every ranker row — this check is now considered a standard requirement for
  any future cross-corpus comparison in this project, given it has caught a real scoping bug
  every time it's been checked.
- 10 ranker combinations tested: BM25, Dense, Hybrid, Hybrid+Temporal, Hybrid+Metadata, Final,
  BM25+Temporal, Dense+Temporal, TemporalOnly, MetadataOnly — across both corpora, with dual-
  path evaluation (`metrics.py` + `bootstrap_significance.py`) and full pairwise significance
  testing.
- **A scaling bug was found and fixed mid-round**: `BM25+Temporal` was initially computing
  temporal's contribution against BM25's raw score scale rather than the RRF scale everything
  else uses — this made temporal appear to contribute nothing to BM25 (identical results to
  BM25 alone, including identical CI bounds — flagged via the same "identical results = bug"
  heuristic used throughout the project). Fixed to use RRF scale consistently.
- **Bonferroni correction applied**, **corrected twice on 2026-09-28.** *First*, the
  original count used a 95% CI-overlap test, which is invalid for a paired design
  (every ranker is scored on the same query set) and discarded the within-query
  correlation; it was replaced by a paired bootstrap on per-query metric
  differences (50,000 resamples, shared resample matrix, +1-corrected two-sided
  p). *Second*, the correction was moved from the **label level to the system
  level**: several of the 10 rankers are not distinct systems. The 10 rankers
  reduce to **6 behavioural equivalence classes on the expanded corpus** (8 on the
  small) — classes defined by an identical ranked top-50 on every scored query
  plus identical per-query metrics (`evaluation/equivalence_classes.py`). Bonferroni
  is now applied over C(k,2) class contrasts (expanded **α = 0.05/15**; small
  **α = 0.05/28**) rather than 45 label-level pairs, which removes tests of
  duplicate behaviour. At class level, **14 of 15 expanded class contrasts survive**
  the query bootstrap (2 of 28 on the small corpus), and **6 are flagged as not
  established** because they fail a robustness check.
- **Clustered sensitivity added** (`evaluation/class_level_significance.py`): every
  class contrast is re-tested with a **decade-cluster bootstrap** (resample query
  decades with replacement) and a **paired sign test**, and is reported as an
  effect size with a 95% CI rather than a bare p-value. The headline temporal
  effect (+0.0977 R@10, 95% cluster CI [+0.067, +0.138]) is confirmed by all three
  tests. The **small-corpus cluster bootstrap is degenerate by construction**
  (only 3 decade clusters, one holding a single query), so the small corpus is not
  taken to contradict the expanded result.
- **Convergence finding** *(corrected 2026-09-28)*: On the expanded corpus, Hybrid+Temporal,
  BM25+Temporal, and TemporalOnly converge to nearly identical scores (R@10=0.373 for all
  three; MRR 0.491/0.491/0.491) — attributed to the z-score-dominance mechanism found in
  Phase B (at β=0.5, temporal's normalized signal is large enough to dominate the blend
  regardless of which base retriever feeds it). These are therefore **one effective result,
  not three independent confirmations** of temporal's value. **An earlier claim in this
  file that the three are "functionally equivalent" is withdrawn:** the behavioural
  equivalence check shows `BM25+Temporal ≡ Hybrid+Temporal` (byte-identical top-50 on
  88/88 queries) but `TemporalOnly` is a **distinct system** with a different top-50 on
  most queries. They are *metrically* indistinguishable, not *behaviourally* identical.

Full detail in `ABLATION_MATRIX_REPORT_V3.md`.

### Phase G — Frontend redesign and timeline visualization (2026-09-27)
**Delivered and verified live by the user.** This was listed as deferred work in earlier
versions of this file; it is now complete.

- **Visual redesign** of the search UI: widened and animated search rail, restyled theme
  (`frontend/src/theme.css`), dark-theme layer contrast fixes.
- **Timeline visualization** (`frontend/src/Timeline.jsx`), dual-track: result distribution
  over corpus distribution, with drag-to-select range, decade click, tooltips, result focus,
  mobile layout and reduced-motion support.
- **Server-side year filtering** across BM25, dense and hybrid retrieval, with **cache
  isolation** for filtered queries and explicit selected ranges driving temporal scoring
  (`api/main.py`, `retrieval/{bm25,dense,hybrid}.py`, `ranking/{ranker,shared_hybrid}.py`).
- **`GET /corpus/decade-density?corpus=expanded|small`** plus a lazily loaded density artifact
  (`api/corpus_stats.py`, `data/corpus_decade_density.json`, built by
  `evaluation/build_decade_density.py`).
- **Honesty features**: the timeline axis derives from observed data rather than a hardcoded
  range, and **partial-decade flags** mark gaps rather than presenting them as measured
  emptiness. This is what made the corpus defect visible — see Phase H.
- **Verification**: timeline honesty/UI checks 35/35; backend tests 19/19; frontend build
  passing. Several defects were found and fixed during this work: a React hook-order crash,
  SVG hit-testing, a decade-click capture bug, empty-result density rendering, and dark-theme
  layer contrast.
- **Environment note**: Windows client-area animation had to be enabled
  (`SPI_SETCLIENTAREAANIMATION`) for the UI to render as designed; the user confirmed
  animations and UI then worked.
- Fixed in the process: an empty result set is reachable through year ranges with no available
  data (e.g. 1880–1889 on the current corpus) — correct behaviour, and a direct symptom of
  Phase H.

### Phase H — Corpus coverage investigation and report corrections (2026-09-27/28)
**This phase found and fixed a build defect that invalidated a headline claim.** Full analysis
in `CORPUS_COVERAGE_FINDINGS.md`; the correction is restated in Section 0 because it is the
single most important thing in this file.

1. **Symptom**: the indexed corpus was documented as 1800–1900 but contained no documents
   dated 1870 or later.
2. **Root cause**: ascending-decade iteration + a single global `MAX_CHUNKS` break in
   `preprocessing/preprocess_expanded.py`. The corpus filled during the 1860s and the break
   discarded every later decade. The per-decade balancing computed just beforehand was thrown
   away by that one statement.
3. **Why it was silent**: the coverage check iterated only decades present in its output, so a
   zero-document decade was structurally incapable of being reported. The build's own
   `Documents per decade (1800-1900)` printout would have shown 58,998 available 1870s
   documents immediately before discarding them; that output was never captured.
4. **Source data exonerated**: streaming the `publication_date` column of
   `Bhawna/ChroniclingAmericaQA` (439,302 train rows) showed **273,010 documents dated 1870+**
   — 62% of the split, silently dropped.
5. **Fix applied**: per-decade chunk budget, target scaling to fit `max_chunks`, and coverage
   validation over *expected* decades that raises `SystemExit` rather than writing a short
   corpus. Verified by `evaluation/dryrun_decade_allocation.py` (all seven in-range decades
   non-zero, 6.0%–13.8%).
6. **Decision taken**: **reframe to 1800–1869, do not rebuild.** The corpus remains as built;
   `corpus_end_year` corrected to 1870 (exclusive) and `check_timeline.py` now reports
   "config matches data exactly".
7. **Dense retriever verified sound** (`evaluation/sanity_dense.py`) — a gate that had been
   outstanding. Dense returns monotone cosine scores in a healthy band (0.729–0.792 for
   L2-normalised embeddings) and retrieves topically correct documents, finding 3 of 5 relevant
   docs for a control query. The low Recall@10 (0.070 vs BM25's 0.275) is therefore an
   **evaluation artifact** (lexical ground truth + rank-5 truncation), not a retriever defect.
   This **weakens** the "generic embedding model" hypothesis and **strengthens** the
   lexical-bias explanation.
8. **Query-set correction**: `q89`/`q98` removed as unsatisfiable (see Section 0). All metrics
   and CIs **regenerated on n=88**, not relabelled.
9. **Driver bug found**: `evaluation/run_ablation_matrix.py` read `data/qrels.json` for the
   *small* arm, but that file is byte-identical to `qrels_expanded.json` — so the small arm
   silently evaluated 90 expanded queries against the small index (R@10 0.1022 instead of
   0.295). The stored v2 figures matched `qrels_small.json` (n=19) exactly, so published
   numbers were correct and the driver had drifted from the run that produced them. Fixed and
   verified: the small arm reproduces 0.295/0.329. **Lesson: a "sanity check" comparing
   *across* corpora cannot detect a ranker that is degenerate *within* one.**
10. **Degenerate rankers measured behaviourally**, not inferred from matching scores
    (`evaluation/check_ranker_distinctness.py`, n=88): `BM25` ≡ `Hybrid` on 88/88 queries
    (α = 1.0 makes Hybrid pure BM25); `Hybrid+Temporal` ≡ `BM25+Temporal` on 88/88;
    `Hybrid+Temporal` matches `TemporalOnly` in the top-10 on 74/88 and produces identical
    metrics. **A content-blind date sort matches the best combined ranker exactly** — so the
    temporal gain reflects **qrels date alignment**, not content+time fusion.
11. **The "direction flip" claim does not reproduce.** Temporal is positive on both corpora.
    The original 10-year "net-negative" was a **stale baseline**: it differenced
    post-standardisation figures against a Hybrid MRR of **0.412 measured at
    `fetch_size=20`** (an abandoned configuration), when the contemporaneous table already
    showed Hybrid at **0.249** and temporal β=0.4–0.5 at **0.290** — ahead. Verified in git
    history (`8043f9b`, `README.md`: *"The previously reported Hybrid MRR=0.412 was measured
    at unstable fetch_size=20 and is not reproducible at the design fetch_size"*). It was
    **not** the BM25/temporal score-scaling bug, which affects a different ranker. This also
    undercuts the "replicated across three debugging passes" robustness claim: the temporal
    arm was re-run each pass while the Hybrid baseline went unversioned.
12. **Bonferroni status of the temporal contrast**: against the 90-test family threshold
    (α = 0.05/90 = 0.000556), `Hybrid+Temporal(β=0.5)` vs `Hybrid` on the expanded corpus
    survives (Δ Recall@10 +0.1205, Δ MRR +0.1777, p < 0.00004 over 50,000 resamples). On the
    small corpus it does not (p = 0.0760). **Caveat resolved 2026-09-28:** the ablation
    matrix's pairwise table previously failed to flag this contrast because it used 95% CI
    overlap; that was a wrong test, not a methodological loose end. The corrected paired
    bootstrap flags it and 32 others. **The content-blind caveat is untouched by this** —
    `TemporalOnly` beats `BM25` and `Hybrid` by the same +0.0977 at p < 0.00004, so
    significance improved while validity did not.
13. **All four master reports rewritten** to describe a 70-year study, plus `README.md`.
    `ABLATION_MATRIX_REPORT_V2.md` was renamed to `..._V3.md` (5 references updated) with a
    changelog; the superseded v2 results JSON is retained for comparison.

---

## 3. Validated Findings (What Can Be Cited With Confidence)

> **Read this section together with the truncation caveat in §4.** Everything in
> this list is *engineering*-validated: correct index scoping, correct RRF
> fusion, no score-scale bugs, correct multiple-comparisons handling,
> reproducible numbers. None of it is *measurement*-validated, because the
> ground truth these findings rest on is truncated at 5 documents per query and
> penalises depth-sensitive rankers disproportionately. Items 1 and 2 below are
> therefore **unconfirmed with a known positive confound**, not safe to cite as
> established. Item 3 is unaffected, because it is a null result about a
> component that was inert.
>
> **Updated 2026-09-28 — two of these items were re-opened and one was retracted.**
> Item 1 originally read "temporal reranking's value is corpus-span-dependent" and
> **does not reproduce**; it is corrected in place below. Item 2's status is
> unchanged in ranking but its *interpretation* shifted: the Dense retriever is now
> verified functional, so the gap is an evaluation artifact rather than a retriever
> defect. **The list below should be read as "what survives scrutiny", not "what was
> confirmed"** — three separate claims in this project have failed re-measurement
> during the corpus-coverage investigation (Phase H).

1. **~~Temporal reranking's value is corpus-span-dependent (net-negative on 10-year,
   significantly positive on 100-year).~~ CORRECTED 2026-09-28 — this claim does not
   reproduce.** Re-measured on the corrected 70-year corpus (n=88), temporal
   reranking is **positive on both corpora**: +0.084 Recall@10 over hybrid on the
   10-year corpus (p=0.077, underpowered at n=19) and +0.120 Recall@10 / +0.178 MRR
   on the 70-year corpus (p < 0.00004). **Corpus span modulates the magnitude of
   the temporal gain, not its sign.**

   **Cause of the old 10-year "net-negative" — stale baseline, not the scaling bug.**
   It compared post-standardisation figures against a Hybrid MRR of **0.412 measured
   at `fetch_size=20`**, a configuration later abandoned. The contemporaneous table
   already showed Hybrid at **0.249** and temporal β=0.4–0.5 at **0.290** — *ahead*.
   Two incompatible pipelines were differenced against each other. Verified in git
   history (`8043f9b`, `README.md`: *"The previously reported Hybrid MRR=0.412 was
   measured at unstable fetch_size=20 and is not reproducible at the design
   fetch_size"*). It was **not** the BM25/temporal score-scaling bug, which affects
   `rank_bm25_temporal` — a different ranker. This also undercuts the "replicated
   across three debugging passes" claim: the temporal arm was re-run each pass while
   the Hybrid baseline went unversioned. See `TEMPORAL_RERANKING_FINDING_REPORT.md`.

   What survives: temporal reranking is a large, unambiguous improvement **over the
   base it is applied to**, and the improvement is larger on the 70-year corpus than
   on the 10-year corpus. **It survives Bonferroni correction on the expanded corpus**
   (α = 0.05/90 = 0.000556; p < 0.00004 over 50,000 resamples) but not on the small
   corpus (p = 0.0760). What does **not** survive is any claim that temporal
   reranking is *harmful* on a narrow corpus, or that it significantly beats BM25.
   On the 70-year corpus it **ties** BM25 (−0.005 Recall@10, p=0.87; +0.056 MRR,
   p=0.20). The prior "STRONGLY POSITIVE" framing is **withdrawn**.

   **🚨 And the surviving gain is attributable to date alignment, not temporal
   reasoning.** `TemporalOnly` is **content-blind** — it takes the BM25 candidate pool
   and sorts purely by publication year — and it scores **exactly** the same as the
   best combined ranker (MRR 0.491, top-10 identical on 74/88 queries). A ranker that
   never examines what a query is *about* matches the best content+time ranker
   exactly. Because the qrels are decade-aligned with their queries **by
   construction** (term-overlap matching on queries that name the decade), this
   instrument cannot separate genuine temporal relevance from ground-truth date
   alignment. **Significance does not rescue this: the content-blind equivalence holds
   regardless of p-value.** Any citation of the temporal gain must carry this caveat.

   The measured cross-corpus difference remains **inflated by an unknown amount, and
   whether it survives at all is not determinable from a top-5-truncated reference.**
   An earlier version of this entry claimed the gain holds "despite an evaluation bias
   that favors BM25"; that reasoning is **withdrawn**, because signing the bias would
   require knowing what lies beyond rank 5.

2. **Dense retrieval measures worse than every other method** on this corpus — the only
   comparison that survives Bonferroni correction across the full ablation matrix. Candidate
   explanations: (a) qrels construction is lexically biased against semantic matches
   (term-overlap-based), and (b) `all-MiniLM-L6-v2` is a generic, non-domain-tuned embedding
   model that may struggle with 19th-century OCR'd text with archaic spelling — **(b) is a
   hypothesis, not directly verified**.

   **Update 2026-09-28: the retriever itself is verified sound** (`evaluation/sanity_dense.py`).
   Dense returns correctly-ordered cosine scores in a healthy band (0.729–0.792 for
   L2-normalised embeddings) and retrieves topically correct documents, finding 3 of 5
   relevant documents for a control query. The low aggregate score is therefore an
   **evaluation artifact, not a retriever defect** — which weakens explanation (b) and
   strengthens (a), since term-overlap ground truth systematically favours lexical match.
   **Both the gap and its cause remain unestablished, and the measured gap is inflated by
   an unknown amount with an undetermined sign:** on the 70-year
   corpus Dense can reach only 11% of the reference in its top-20 versus BM25's 37%, so the
   gap is materially confounded and **whether it survives at all is not determinable**. This
   finding must not be presented as a demonstrated property of the retrievers.

3. **Metadata ranking contributes nothing**, confirmed multiple independent ways (constant
   neutral score due to unpopulated corpus fields; `MetadataOnly` ranker performs identically
   to `BM25` alone; `Hybrid+Metadata` performs identically to `Hybrid` alone).

4. **At high temporal weight (β=0.5) with global z-score normalization, the temporal signal
   can dominate the ranking blend regardless of which base retriever feeds it** — meaning
   "Hybrid+Temporal," "BM25+Temporal," and "TemporalOnly" can become functionally
   indistinguishable. This is a real architectural property worth discussing, not just a
   coincidence.

5. **Vocabulary drift, as tested, is a null result** — the experimental design (term-overlap
   qrels + explicit temporal-marker queries) cannot distinguish genuine language-change effects
   from qrels construction artifacts. This is a negative result worth including for scientific
   completeness, with the proper redesign documented as future work.

6. **Corrected 2026-09-28 — most comparisons now survive multiple-comparison
   correction, but the surviving set is still measured on a compromised
   instrument.** The original statement here ("almost no result survives; only
   *Dense is worse than everything* holds up") rested on a 95% CI-overlap test
   that is invalid for this paired design, over a family padded with tests of
   duplicate behaviour. Replaced with a paired bootstrap run over **behavioural
   equivalence classes**, **14 of 15 expanded class contrasts survive**
   (2 of 28 on the small corpus). This should *not* be read as a broad
   strengthening of the paper's conclusions: the same comparison that now shows
   a large, highly significant gain (+0.0977 R@10, 95% cluster CI
   [+0.067, +0.138], robust to query bootstrap, decade-cluster bootstrap and
   sign test) also shows a **content-blind ranker achieving that same gain
   without reading the query**. Statistical confidence in the *number* has
   increased while the instrument's ability to interpret the *number* has not.
   Resampling robustness is not validity against a biased reference: the
   date-alignment confound operates *within* every decade, so the cluster
   bootstrap cannot detect it. The paper should still state most retriever
   orderings as suggestive rather than proven, and must carry the qrels
   truncation and date-alignment caveats wherever the temporal gain is cited.

---

## 4. Known Limitations / Caveats (Must Be Disclosed in Paper)

- **⚠️ HEADLINE — Qrels are truncated at rank 5, so Recall@10/MRR throughout this
  project is a floor, since qrels cannot credit a document beyond rank 5 for any
  method.** This is the single most important caveat in the project and it is
  distinct from the lexical-bias caveat below.
  - All ground truth (`generate_qrels.py`, `generate_independent_qrels.py`,
    `generate_expanded_qrels.py`) returns **exactly 5 relevant documents per
    query**: `qrels_small.json` = `{5: 19}`, `qrels_expanded.json` =
    `{5: 88, 0: 20}` (108 entries after q89/q98 were removed; the two single-reference
    queries that previously appeared as `{1: 2}` *were* q89 and q98),
    `qrels_original.json` = `{5: 20}`. Those 5 are the
    **top 5 of a term-overlap ranking**, not a complete relevance judgment.
  - A genuinely relevant document that a method retrieves but that falls outside
    the reference's top 5 is **invisible to the metric** and earns no credit.
  - Therefore every Recall@10 and MRR number in this project is a **lower
    bound**; true recall is ≥ reported recall by an unknown margin.
  - **The truncation is anti-correlated with depth-sensitive reranking.** A
    reranker that promotes a truly relevant document from rank 30 to rank 3
    earns nothing if the reference omitted it. MRR is the most exposed metric: a
    truly relevant document at rank 1 that the reference excluded scores
    **MRR = 0**. This bears hardest on `TEMPORAL_RERANKING_FINDING_REPORT.md`,
    whose entire claim is about a reranker that moves documents within and
    across the ranking.
  - **Why this is more fundamental than lexical bias:** lexical bias makes the
    reference *systematically skewed* (recoverable in principle by reweighting);
    truncation makes it *systematically incomplete* (recoverable only by
    regenerating without a top-K cut).
  - **Not the same as the Jaccard/overlap figures.** Earlier overlap statistics
    in `HUMAN_QRELS_VALIDATION.md` §6 were computed against this truncated
    reference and are therefore not valid measurements of pool quality; see §6b
    there. Those figures should not be cited in either direction.
  - **Fix:** rerun the generators without a `[:5]`-style cut (or raise it well
    above the evaluated depth) and re-run every metric. Until then, no absolute
    recall or MRR figure in this project should be presented as an estimate of
    true retrieval quality.
  - Evidence: `evaluation/check_n90_membership.py`; full analysis
    `HUMAN_QRELS_VALIDATION.md` §6b.
  - **Scope of the damage, measured** (`evaluation/cap_severity_by_corpus.py`):
    - **What the shared reference does guarantee:** all methods in a corpus are
      scored against the *same* 5 documents, so none can be credited for a
      document a competitor is not. That is the full extent of it. It does
      **not** follow that within-corpus orderings are therefore safe, and this
      file previously implied that it did; the implication is withdrawn.
    - **The cap does NOT penalise all methods equally.** Fraction of the
      reference each retriever can reach in its own top-20, 70-year corpus:
      BM25 **37%**, Dense **11%**. Dense's measured recall is depressed by
      truncation roughly 3× more than BM25's.
    - **Consequence, stated at the limit of what the data supports:** the
      measured BM25-over-Dense gap is **inflated by an unknown amount, and
      whether it survives at all is not determinable from a top-5-truncated
      reference.** The *sign* of the uncapped gap cannot be established,
      because establishing it requires knowing what lies beyond rank 5. Any
      earlier wording in this file asserting the bias "runs in BM25's favour"
      or that the finding "is not reversed" is **withdrawn** — the project's
      separate lexical-bias finding is itself a reason reversal stays open, so
      the two confounds compound rather than cancel.
    - **Both corpora are capped at the same value (5)**, so the metric is
      consistently defined. But the cap is **more binding in the 70-year corpus
      for Dense** (reachability 22% → 11%, halved) and only marginally more
      binding for BM25 (41% → 37%). Consequence: the **BM25/Hybrid corpus-span
      temporal claim is the least-confounded form and is the one to cite if any
      is**, but it is still subject to the cap; **`Dense+Temporal` and other
      Dense-involving cross-corpus contrasts carry a large method-asymmetric
      confound** and should be treated as unresolved.
    - **Limit:** reachability bounds the *severity* of the cap, not its sign and
      not its full effect. It cannot reveal how many truly relevant documents lie
      beyond rank 5 — unknowable from a truncated reference by construction.
    - **Net position:** treat every ranking claim in this project as
      **unconfirmed with a known positive confound**. The engineering is sound
      and the measurements are reproducible; the interpretations are not
      licensed by the instrument they were measured on. Resolving this requires
      regenerating the qrels without a top-K cut.

- **Qrels lexical bias**: both corpora's ground truth was built via independent term-overlap
  matching, which structurally favors BM25-style lexical matching and under-credits genuine
  semantic (Dense) matches. This is a recurring, well-documented limitation, not a one-off bug.
  **This is separate from, and subordinate to, the truncation caveat above** — the reference is
  both skewed *and* incomplete, and the incompleteness is the more serious of the two.
- **The 20 zero-reference-document queries are EXCLUDED from the reported n=88.**
  `run_ablation_matrix_v2.py:22` filters `[q for q in qrels if q.get('relevant_doc_ids')]`,
  so 110 generated queries become 90 evaluated. They therefore do **not** deflate the reported
  figures. Confirmed by `evaluation/check_n90_membership.py`. The 90 that remain are
  `{5: 88}` — i.e. the truncation caveat above applies to all of them.
- **Human qrels have weak inter-annotator reliability.** The v3 double-annotation round
  (22 queries, 490 judgments per annotator, q21 excluded) yielded Cohen's κ = 0.257
  (unweighted), weighted κ = 0.289, PABAK = 0.278 — all in the "weak" band (< 0.60).
  Stuart-Maxwell χ² = 11.20, p = 0.0037 indicates systematic marginal bias. Annotator 2
  was more generous than Annotator 1. Protocol deviations (q21 inclusion, no calibration,
  no-genuine no-date controls, no date-trap augmentation) are documented in
  `DOUBLE_ANNOTATION_PREP.md` §0. The human qrels provide a directional check with a
  non-lexical ground truth, **not** a confirmatory instrument. All citations must carry
  the weak-agreement caveat. See `HUMAN_QRELS_VALIDATION.md` for the earlier n=10
  single-rater pilot (`qrels_human_annotated_v2_singlerater.json`, κ=null).
- **Sample sizes are small relative to the number of comparisons made**: n=19 (small corpus)
    and n=88 (expanded corpus) queries, against 90 total pairwise significance tests. Most
    individual comparisons do not survive multiple-comparisons correction.
- **Metadata (period/location) fields are unpopulated** in the underlying corpus — the
    metadata ranking component's non-contribution is a data limitation, not necessarily a flaw
    in the ranking approach itself.
- **Dense's weakness may be embedding-model-specific**, not an inherent property of semantic
    retrieval on historical text — `all-MiniLM-L6-v2` is generic and not domain-tuned; this
    hasn't been tested against alternatives.
- **The vocabulary-drift null result reflects a flawed experimental design, not evidence
    against vocabulary drift as a real phenomenon.**
- Corpus-scoping bugs (accidentally querying the wrong/unscoped index) were a **recurring
    failure mode** during this project's evaluation work — any future evaluation script should
    include the identical-to-3-decimals sanity check as standard practice.
- **No raw-score merge exists in the main evaluation pipeline.** Confirmed clean by
  AST-level audit (`python evaluation/audit_raw_score_merge.py`, exit 0). All fusion is
  rank-based RRF; the one script that ever had the bug was the annotation-pool builder,
  which is not part of the main pipeline. See `AUDIT_RAW_SCORE_MERGE.md`.
- **Temporal score calibration is inconsistent and its constants are not reproducible.**
  `ranking/normalization_stats.json` reuses an RRF-scale `dense_std` for raw Dense scores, so
  RRF temporal rankers are temporal-dominant (adjustment/base ratio ~1.34) while
  `Dense+Temporal` is too weak to reorder (~0.18). The generating script
  `evaluation/compute_norm_stats.py` is referenced but absent from the repo.


---

## 5. Open / Deferred Work (Not Yet Done)

From the original project roadmap:
- **Non-lexical (human-annotated) qrels — ✅ COMPLETED (with deviations, 2026-10-14).**
  v3 double-annotation round complete: 22 queries (q21 excluded), 490 judgments per annotator.
  κ = 0.257 (weak; below 0.60 moderate threshold). Protocol deviations documented in
  `DOUBLE_ANNOTATION_PREP.md` §0: q21 included despite being calibration-only, no Step 0
  calibration performed, no-date controls were all explicit-year, no date-trap augmentation.
  See `HUMAN_QRELS_VALIDATION.md` for the v1 pilot (n=10) and `DOUBLE_ANNOTATION_PREP.md` §8
  for v3 results.
- **Learning-to-Rank (LTR)** — not started. Replacing the hand-weighted linear blend with a
  learned ranker. Larger, more open-ended than the qrels work; treated as later-phase scope.
- **Source/provenance scoring** — not started, and not yet scoped (no design doc exists yet).
- **Redesigned vocabulary-drift experiment** — not started. See
  `BACKLOG_VOCAB_DRIFT_GENUINE_TEST.md` for the proposed design (human-annotated qrels,
  temporal-marker-free queries, cross-decade semantic-equivalence testing). Depends on the
  human-annotated qrels infrastructure above, so natural to bundle after that work lands.
- **External user study** — not started; lowest priority, depends on system being in a state
  ready for outside users.
- **Timeline visualization — ✅ COMPLETE (2026-09-27).** Delivered and verified live; see
  Phase G. Partial-decade flags in the timeline are what surfaced the corpus defect in
  Phase H.
- **Corpus rebuild to 1800–1900 — not started, and now the top-priority open item.** The
  build script is already fixed; `CORPUS_COVERAGE_FINDINGS.md` §3 gives the dry-run allocation
  showing all ten decades covered within the existing 50,000-chunk budget. Until it runs, no
  cross-century temporal claim is testable and the project is scoped to 70 years.
- **Temporal score-scaling fix — not started.** Per-base constants need re-deriving and the β
  sweep re-running so the base retriever participates. Recall is currently flat from β=0.5
  through β=1.0, the signature of a swamped base.
- **Dense retrieval investigation — not started.** The retriever is verified functional, so
  the cause of its 0.070 Recall@10 is genuinely open. At α=0.5 it degrades the hybrid base by
  0.121 MRR, which is currently the weakest part of the system.
- **The paper writeup** — not started, but does not need to wait on the above. Can begin now,
  structured around what's already validated (Sections 1–4), with open items noted as future
  work / limitations rather than blockers.

Also noted but not yet acted on:
- Document view currently shows only cleaned/indexed text; raw OCR and scanned page images are
  supported by the underlying Chronicling America source but not yet surfaced in the UI
- A keyword check for Native American content (Cherokee, Sioux, treaties, etc.) and India/
  South Asian content (East India Co., Calcutta, etc.) was run on the expanded corpus and found
  incidental hits of both, consistent with Chronicling America having no dedicated foreign- or
  Indigenous-affairs coverage but containing era-appropriate incidental mentions — worth citing
  if corpus content/representativeness is discussed in the paper

---

## 6. Key File/Artifact Names Referenced Across Reports

(Some of these exist only in the Antigravity working environment, not in this chat's uploads —
listed here for continuity if you're working from this file with an agent that has repo access.)

- `ranking/ranker.py`, `ranking/temporal_ranker.py`, `ranking/shared_hybrid.py`,
  `ranking/normalization_stats.json`
- `evaluation/metrics.py`, `evaluation/bootstrap_significance.py`,
  `evaluation/grid_search.py`, `evaluation/rrf_sweep_results.json`,
  `evaluation/rrf_sweep_small_corpus_results.json`, `evaluation/ablation_rankers.py`,
  `evaluation/run_ablation_matrix.py`, `evaluation/ablation_matrix_results.json` (current,
  n=88), `evaluation/ablation_matrix_results_v2.json` (superseded n=90, retained),
  `evaluation/bonferroni_check.py`, `evaluation/generate_expanded_qrels.py`,
  `evaluation/temporal_evidence.py`
- Corpus-coverage investigation (Phase H):
  - `preprocessing/preprocess_expanded.py` — per-decade budget, coverage validation
  - `evaluation/dryrun_decade_allocation.py` — verifies the fixed decade allocation
  - `evaluation/sanity_dense.py` — dense retriever soundness check
  - `evaluation/check_ranker_distinctness.py` — behavioural within-corpus ranker comparison
  - `evaluation/measure_qrel_exclusion.py` — n=90 vs n=88 comparison
  - `evaluation/temporal_beta_sweep_n88.py` + `temporal_beta_sweep_n88.json` — β sweep with a
    genuine hybrid base (α=0.5), which the ablation matrix lacks
  - `evaluation/build_decade_density.py`, `data/corpus_decade_density.json`
  - `api/corpus_stats.py` — lazy density loader, partial-band computation
  - `CORPUS_COVERAGE_FINDINGS.md` — root-cause record
- Timeline (Phase G): `frontend/src/Timeline.jsx`, `frontend/src/theme.css`,
  `frontend/src/App.jsx`, `evaluation/check_timeline.py`
- `explainability/feature_explainer.py`
- `api/main.py` (includes `/document/{parent_doc_id}` canonicalization logic)
- `frontend/src/App.jsx` (timeline state, URL range state, requests, result focusing)
- `data/qrels_small.json`, `data/qrels_original.json` / `qrels_1800_1810_original.json`,
  `data/qrels_expanded.json` (88 scored of 108 entries)
- `indexing/index_small_corpus.py`
- Reports: `eths-project-status.md` (original), `TEMPORAL_RERANKING_FINDING_REPORT.md`
  (rewritten 2026-09-28), `VOCABULARY_DRIFT_NULL_RESULT.md`,
  `BACKLOG_VOCAB_DRIFT_GENUINE_TEST.md`, `ABLATION_MATRIX_REPORT_V3.md` (renamed from v2),
  `CORPUS_COVERAGE_FINDINGS.md`, `AUDIT_RAW_SCORE_MERGE.md`, `DOUBLE_ANNOTATION_PREP.md`,
  `ANNOTATOR_GUIDELINES_V3.md`, `HUMAN_QRELS_VALIDATION.md`, `V1_METRIC_CITATIONS_REVIEW.md`
- Human qrels infrastructure (v3 double-annotation, 2026-10-06 to 2026-10-14):
  `evaluation/build_annotation_pools_v3.py`, `evaluation/merge_annotations.py`,
  `evaluation/agreement_analysis_v3.py`, `evaluation/compute_weighted_kappa_bootstrap_v3.py`,
  `evaluation/exclude_q21_v3.py`, `evaluation/annotation_history_audit_v3.py`,
  `evaluation/audit_annotation_history.py`, `evaluation/verify_query_set.py`,
  `evaluation/print_query_comparison.py`
- v3 qrels outputs: `data/qrels_human_annotated_v2.json`,
  `data/qrels_human_annotated_v2_audit.json`,
  `data/qrels_human_annotated_v3_agree_strict.json`,
  `data/qrels_human_annotated_v3_agree_adjacent.json`,
  `evaluation/annotation_history_audit_v3.json`, `data/annotation_pools_v3.json`
- Annotation UI: `annotation_package/data/annotation/index.html`, `annotation_pools.json`

---

## 7. How to Use This File

If you're an AI assistant picking this project up fresh: read this whole file before doing
anything else. The debugging history in Section 2 is not incidental color — it's the basis for
why the findings in Section 3 can be trusted and why the caveats in Section 4 exist. Do not
restate a finding more strongly than Section 3/6 (Bonferroni) supports.

**Before citing anything, check the corrections in Section 0.** Three things changed on
2026-09-28 and invalidate earlier framing: the corpus is **70 years (1800–1869)**, not 100;
the **"direction flip"** temporal finding does not reproduce; and the temporal gain is
**matched by a content-blind date sort**, so it reflects qrels date alignment rather than
temporal reasoning. The ablation's only Bonferroni-surviving finding — Dense being worst — is
the one most contaminated by the rank-5 truncation, and its retriever is now verified sound.

If asked to draft the paper writeup, structure it around: (1) system architecture, (2) the
corpus-coverage defect and its fix as a disclosed methodological finding, (3) the ablation
matrix as supporting/contextualizing evidence with the Bonferroni-corrected significance
appropriately hedged, (4) the temporal-reranking result stated narrowly — a large gain over
its own base that a content-blind date sort matches exactly, (5) the vocabulary-drift null
result as a disclosed negative finding, (6) limitations, (7) future work. **The temporal
corpus-span finding should no longer be presented as the central result**; it does not
reproduce.

## Progress note 2026-11-06: corpus expansion preprocessing+indexing complete. chunks_expanded_1900.jsonl (49,997 chunks) indexed into OpenSearch index eths_chunks_1900 (49,997 docs). Embeddings present in JSONL (all-MiniLM-L6-v2, 384-dim). config.corpus_end_year reverted to 1870. Original chunks.jsonl/chunks_expanded.jsonl untouched. No qrels/eval. Embedding time embedded in preprocess run; indexing time 51.84s.

## Progress note 2026-11-06 (safety check): Full _cat/indices listed. Only system indices (.opensearch-observability, .plugins-ml-config) plus new eths_chunks_1900 (49,997 docs) present. Backend queries index_name=ethsearch_chunks (configs/config.yaml), which does NOT exist in this OpenSearch instance. Therefore the live app has no searchable data in this environment � a serious separate issue unrelated to corpus expansion. Nothing was broken by this work (ethsearch_chunks absent before and after). Corpus-expansion safety check satisfied: no production index existed to touch.

## Progress note 2026-11-06 (volume check): docker-compose.yml has no volumes; docker inspect shows no mounts. OpenSearch data is ephemeral � container restart wipes all indices. Missing ethsearch_chunks is routine (not rebuilt this session), not an unexpected deletion. No rebuild performed; deliberate decision pending.

## Progress note 2026-11-06 (overlap check): chunks_expanded.jsonl (50k) vs chunks_expanded_1900.jsonl (49,997): 30,136 shared chunk IDs (60.3% of old). Shared IDs have identical text. Old is NOT a subset of new. Conclusion: different sampling, mostly non-overlapping; qrels/rankings cannot fully carry forward.

## Progress note 2026-11-06 (survival check): v3 strict-agree qrels (19 queries): 7 full survival, 12 partial survival, 0 zero survival (at parent_doc_id level). All judged-relevant documents have at least one surviving representative in eths_chunks_1900. Fix is cheap: filter judgments to surviving docs; no re-annotation required.

## Progress note 2026-11-06 (human fix + qrels): Created data/qrels_human_annotated_v3_1900corpus.json (19 queries, filtered to surviving parent docs). Created data/qrels_expanded_1900.json (110 queries, term-overlap). Ranker re-run against eths_chunks_1900 pending (requires parameterizing index_name/qrels path in ablation scripts). TemporalOnly comparison not yet computed.

## Progress note 2026-11-06 (ranker re-run): Expanded-1900 corpus (108 queries): TemporalOnly MRR=0.540 R@10=0.362 matches Hybrid+Temporal and BM25+Temporal (both 0.540/0.362). Central finding replicates on new corpus. Metrics saved to evaluation/ablation_expanded_1900_metrics.json.

## Progress note 2026-11-06 (overlap): TemporalOnly produces identical top-10 to Hybrid+Temporal (and BM25+Temporal) on 88 of 108 evaluated queries (81.5%). Matches original finding's evidentiary bar.

## Progress note 2026-11-07: No-date control pools built from eths_chunks_1900 -> data/annotation_pools_v3_nodate_control.json. Pool sizes: nd1 24, nd2 25, nd3 27, nd4 30, nd5 30 candidates. All 5 queries parse to temporal_type none. Config restored. Existing v3 pools untouched.

## Progress note 2026-11-08: No-date control agreement analysis complete (evaluation/nodate_control_agreement.json). Pooled kappa 0.1101, weighted 0.1273, agreement 43.4%. Per-query marginals show nd4 has systematic 0/1 label swap between annotators (a1: 0=3,1=17; a2: 0=17,1=3). Methodology matches v3 (Cohen's kappa, 3x3, labels 0/1/2). Disagreement examples extracted for qualitative review.

## Progress note 2026-11-08: nd4 check: the 0<->1 pattern is NOT a clean labeling-convention swap. a1=0 -> a2 mostly 0 (2/3); a1=1 -> a2 mostly 0 (10/17); a1=2 -> a2 splits (5 twos, 5 zeros). Directional bias (annotator 2 stricter), not a systematic convention mismatch. Genuine disagreement.
