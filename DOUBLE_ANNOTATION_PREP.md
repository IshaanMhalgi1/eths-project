# Double-Annotation Round — Extended Query Set Proposal

**Prepared**: 2026-10-11 | **Status**: FOR REVIEW — no annotation until approved

---

## 1. Reusability of Annotator 1 v2 Labels — PENDING VERIFICATION

| Aspect | Verdict | Detail |
|--------|---------|--------|
| **Reusable for 10 v2 queries** | **NOT CONFIRMED** | A1's v2 labels (183 rows, 10 queries) were produced under **v1 guidelines** (`ANNOTATOR_GUIDELINES.md`), which instruct annotators to factor temporal conformance into the grade (e.g., "Relevant (2): Document's actual publication date... is 1806"). v3 guidelines **separate** topical relevance from period conformance and **hide dates by default**. If the instrument differs, the v2 labels are **not reusable** and A1 must relabel all 10 queries under v3. |
| **Reusable for new queries** | **NO** | v2 labels don't exist for new queries. |
| **Protocol continuity** | **PARTIAL** | v2 pool = v3 pool for the 10 queries (same 183 candidates), but v3 changes: (a) date-hidden default, (b) topical/period separation, (c) no date toggle. |
| **Annotator 1 workload** | **UNCERTAIN** | If v2 labels not reusable: A1 relabels all 23 queries fresh. If reusable: A1 labels 13 new queries only. |

**Action required**: Compare v1 guidelines (temporal instructions §30-50) vs. v3 guidelines (§3). If they differ materially, **do not reuse** A1 v2 labels. Recommendation: **assume not reusable until verified**; plan for A1 to relabel all 23 queries.

---

## 2. Proposed Extended Query Set (23 queries total)

### A. Core 10 — v2 queries (A1 relabels under v3 unless verified reusable)

| Query | Type | Candidates | Notes |
|-------|------|------------|-------|
| q10 | range (1804-1808) | 7 | tax land assessment |
| q9 | range (1800-1805) | 10 | political news congress |
| q14 | before_after (>1805) | 9 | shipping port arrivals |
| q33 | explicit_year (1825) | 24 | Erie Canal completion |
| q31 | explicit_year (1823) | 17 | Monroe Doctrine |
| q42 | explicit_year (1838) | 22 | Trail of Tears |
| q71 | explicit_year (1861) | 30 | Fort Sumter |
| q1 | none | 18 | strayed horse ad |
| q3 | none | 22 | runaway slave ad |
| q101 | none | 24 | agricultural fair |

**Subtotal**: 10 queries, 183 candidates. A1 v2 labels exist but **instrument differs** — see §1.

---

### B. Re-adjudication Queries (2 queries)

| Query | Type | Why Include | A1 Action |
|-------|------|-------------|-----------|
| q25 | none (Era of Good Feelings) | Only 3/5 term-overlap refs fall within Era of Good Feelings; needs human re-adjudication | Fresh label |
| q57 | none (Manifest Destiny / Polk) | Removed from term-overlap qrels: all 5 refs dated 1829-1839, **0/5 inside Manifest Destiny (1843-1853)**. Corpus has era-appropriate material. Needs human qrels. | Fresh label (was excluded from auto-qrels) |

---

### C. Date-Trap Queries (6 queries) — **NO OVERLAP with Core 10**

**Design**: Explicit-year queries where the candidate pool *deliberately includes* topically relevant documents from the wrong decade. Pool construction adds 5-10 "trap" candidates per query from adjacent decades that are topically on-target but period-mismatched.

| Query | Named Year | Trap Decades | Topic | Rationale |
|-------|------------|--------------|-------|-----------|
| q22 | 1813 | 1830s-1840s, 1800s | War/naval | British blockade: later naval histories vs. contemporary |
| **q36** | **1826** | **1840s-1850s, 1810s** | **Temperance (social reform)** | **Temperance movement recurs 1820s-1850s; later moral-reform retrospections vs. contemporary** |
| q24 | 1815 | 1830s-1840s, 1800s | War/land battle | Battle of New Orleans: later memoirs vs. contemporary reports |
| q44 | 1837 | 1850s (retrospectives), 1820s (pre-Panic) | Financial crisis | Panic of 1837 analyzed in later financial histories |
| q53 | 1849 | 1860s-1870s (memoirs), 1840s (pre-Gold Rush) | Migration/economy | Gold Rush memoirs vs. contemporary reports |
| q61 | 1850 | 1870s (Reconstruction retrospectives), 1840s (pre-Compromise) | Politics/slavery | Compromise of 1850 reinterpreted post-Civil War |

**Note**: q31 and q42 are **removed** from date-trap list because they are in Core 10. **q21 is NOT included** — it was dropped from v2 due to prior spot-checking and chance-level agreement (κ = −0.012). **q23 (Treaty of Ghent) replaced with q36 (temperance 1826)** to diversify topics: the original set had three 1810s war queries (q22, q23, q24); q36 adds a social-reform topic recurring across 1820s-1850s in a different decade. q22, q24, q44, q53, q61, q36 all from `qrels_expanded.json` (explicit_year, 5 refs each).

**Distinct topics covered (≥4)**: War/naval (q22, q24), Temperance/social reform (q36), Financial crisis (q44), Migration/economy (q53), Politics/slavery (q61) = **5 distinct topics**.

**Pool construction**: For each, take union-of-top-20s from BM25/Dense/Hybrid **plus** 5-10 manually added candidates from the trap decades that are topically relevant (verified by keyword match + human spot-check). Total ~25-35 candidates/query.

---

### D. No-Date Queries (5 queries)

**Design**: `temporal_type=none` queries — no explicit period in the query text. Tests whether annotators impose phantom date constraints. Relevant documents cluster in time for **topical reasons** (genre, event type), not because the query names a date.

| Query | Text | Temporal Type | Why Include (1-line reason) |
|-------|------|---------------|----------------------------|
| q2 | flour and grain market prices | none | Commodity price reports cluster in market-report genre across decades; no named period |
| q4 | military officer appointments | none | Military registers span 1800-1869; appointments reported continuously, no query-named period |
| q102 | temperance pledge total abstinence | none | Temperance pledges appear 1820s-1850s as a genre; query names no date (from `qrels_expanded.json`) |
| q103 | marriage license ceremony announcement | none | Marriage announcements are a standing newspaper feature 1800-1869; no date in query (from `qrels_expanded.json`) |
| q104 | church revival camp meeting | none | Camp meeting reports cluster 1800-1840 (Second Great Awakening) but query has no date (from `qrels_expanded.json`) |

---

## 3. Summary Statistics

| Category | Queries | Candidates (est.) | A1 Labels |
|----------|---------|-------------------|-----------|
| Core v2 (relabel under v3) | 10 | 183 | Fresh (v3) |
| Re-adjudication (q25, q57) | 2 | ~40 | Fresh |
| Date-trap (6 queries, no overlap) | 6 | ~150-200 | Fresh |
| No-date (5 queries) | 5 | ~100-150 | Fresh |
| **TOTAL** | **23** | **~470-570** | **All fresh under v3** |

---

## 4. Staged Annotation Plan

| Stage | Queries | Annotators | Rationale |
|-------|---------|------------|-----------|
| **Stage 1** | q25, q57, q22, q23, q24, q44, q53, q61 (6 traps), q2, q4, q102, q103, q104 (5 no-date) = **13 queries** | Both A1 & A2 fresh | New queries only; no legacy label conflicts; validates v3 instrument on diverse types before core |
| **Stage 2** | q10, q9, q14, q33, q31, q42, q71, q1, q3, q101 = **10 core queries** | Both A1 & A2 fresh (or A1 v2 if verified reusable) | Core ablation queries; agreement on these directly bears on main findings |

**Stage 1 first** isolates the v3 instrument validation from the core queries. If A1 v2 labels are later verified reusable, Stage 2 can reuse them; otherwise both annotators label Stage 2 fresh.

---

## 5. Judgment Count & Pool Options

| Pool Type | Candidates/Query (est.) | Stage 1 (13 queries) | Stage 2 (10 queries) | **Total (23 queries)** | Per Annotator |
|-----------|-------------------------|----------------------|----------------------|------------------------|---------------|
| **Full pool** (union top-20 + traps) | 25-35 | ~325-455 | 183 (existing) | **~508-638** | 508-638 |
| **Trimmed pool** (top-10 per retriever) | 15-25 | ~195-325 | 183 | **~378-508** | 378-508 |

**Pool-size decision rule**: After building pools, both annotators label the **first two Stage 1 queries** (q25, q57) under the full pool. Time each query. If mean time/query ≤ 12 minutes, proceed with **full pool** for remaining 11 Stage 1 queries. If > 12 minutes, switch to **trimmed pool** (top-10 per retriever) for the remaining queries. Record the decision and timing in the annotation log. Stage 2 (core 10) uses the same pool type as chosen for Stage 1.

**Recommendation if no timing data**: **Full pool for both stages**. The trimmed pool saves ~25% effort but discards the tail where trap/date-sensitivity effects are most visible. Since the primary analyses (date-trap, no-date, period conformance) depend on seeing the full distribution of candidates including low-ranked traps, the full pool is necessary. Trimmed-pool agreement can be computed post-hoc as a sensitivity check.

**Judgment counts per annotator (full pool)**: ~508-638 judgments each. At ~20 sec/judgment, ~2.8-3.5 hours per annotator. Can be split across 2-3 sessions.

---

## 6. Candidate Pool Construction for New Queries (13 queries: q25, q57, 6 date-trap, 5 no-date)

1. **Base pool**: Union of top-20 from BM25, Dense, Hybrid (canonical ID dedup) → ~50-60 candidates
2. **Date-trap augmentation** (6 date-trap queries only): Add 5-10 candidates from trap decades that are topically relevant but period-mismatched
3. **Shuffle**: Stable per-(query, annotator) seed (same as v2)
4. **Scores hidden**: Stripped from pool JSON
5. **Metadata preserved**: `publication_year`, `historical_start`, `historical_end`, `historical_period`, `location` retained for post-annotation period-conformance computation

**Target pool size**: ~25-35 candidates per new query.

---

## 7. Annotation Protocol

| Step | Action |
|------|--------|
| 0 | **Calibration**: Both annotators independently label **q21** (War of 1812 navy battles, previously spot-checked, κ = −0.012 in v1) **plus one non-study query** (e.g., a held-out explicit_year query not in the 23). Compare labels, discuss disagreements, and **freeze the guideline** (no further wording changes). Calibration labels are **excluded from all κ computations and qrels**. |
| 1 | **Review this proposal** — approve/reject queries, adjust trap decades |
| 2 | **Build pools** for 13 Stage 1 queries (`evaluation/build_annotation_pools_v3.py`) |
| 3 | **Serve UI** with date-hidden default: `cd data/annotation && python -m http.server 8080` (use `?dates=hidden` for labeling) |
| 4 | **Timing trial**: Both annotators label first two Stage 1 queries (q25, q57) under full pool; record time/query |
| 5 | **Pool-size decision**: If mean ≤ 12 min/query → full pool; else → trimmed pool for remaining Stage 1 |
| 6 | **Stage 1**: Both annotators label remaining Stage 1 queries fresh under v3 |
| 7 | **Export Stage 1**: `data/annotation_v3_annotator1_stage1.json`, `data/annotation_v3_annotator2_stage1.json` |
| 8 | **Validate Stage 1**: `evaluation/validate_annotation_export_v3.py` |
| 9 | **Stage 2**: Both annotators label 10 core queries (fresh unless A1 v2 verified reusable) |
| 10 | **Export Stage 2**: `data/annotation_v3_annotator1_stage2.json`, `data/annotation_v3_annotator2_stage2.json` |
| 11 | **Merge all**: `evaluation/merge_annotations_v3.py` → qrels with both grades + `period_conform` flags |
| 12 | **Agreement**: Compute unweighted κ, linear-weighted κ, per-query, clustered bootstrap CI |

**Calibration rationale**: q21 is the most problematic v1 query (chance agreement). Re-labeling it under v3 with both annotators establishes a shared understanding of the topical/period separation before the study queries. The non-study query checks general alignment. Both are discarded from analysis.

---

## 8. Grade Threshold & Agreement Metrics (Fixed Before Annotation)

| Metric | Threshold | Reported |
|--------|-----------|----------|
| Binary relevance (Recall, MRR, etc.) | **≥ 1** (grades 1+2) | Primary |
| High-precision relevance | **≥ 2** (grade 2 only) | Secondary |
| **Unweighted Cohen's κ** | — | Primary agreement |
| **Linear-weighted κ** | — | Reported alongside |
| Bootstrap CI | Query-clustered, 20k resamples, seed 20261011 | Both κ types |

---

## 9. Planned Analyses & Primary Qrels Variant per Contrast

| Analysis | Type | Primary Qrels Variant | Secondary / Sensitivity |
|----------|------|----------------------|-------------------------|
| **Inter-annotator agreement** (κ, weighted κ, per-query, bootstrap CI) | Inferential | Double-annotated v3 qrels (merged A1+A2, ≥1 threshold) | ≥2 threshold; unweighted vs. weighted |
| **Retrieval evaluation** (nDCG@10, MAP, Recall@10, MRR) | Inferential | Double-annotated v3 qrels, ≥1 threshold | ≥2 threshold; v2 single-rater qrels (labeled "unvalidated") |
| **Period conformance analysis** (grade vs. period_conform) | Inferential | v3 qrels with metadata-derived `period_conform` flag | Stratify by temporal_type |
| **Date-trap analysis** (grade on trap vs. non-trap candidates) | **Descriptive** | v3 qrels on date-trap queries only | Compare A1 vs A2 trap sensitivity |
| **No-date analysis** (phantom date constraint check) | **Descriptive** | v3 qrels on 5 no-date queries | Compare grade distribution vs. explicit-year queries |
| **Trimmed-pool sensitivity** | Inferential | Top-10-per-retriever subset | Compare κ and metrics to full pool |
| **A1 v2 vs A1 v3 on 183 shared candidates** | **Descriptive** | A1 v2 export (blended topical+period) vs A1 v3 export (topic-only) on same 183 candidates | Report grade shifts by `period_conform` (metadata-derived); caveat: memory/order effects since A1 relabels same items |

**No term-overlap qrels used for any primary analysis in this round.** Term-overlap qrels remain the basis for the 88-query ablation matrix (separate track).

---

## 10. Limitations

1. **Year strings inside passage text**: Even with `?dates=hidden` hiding the metadata `publication_year`, candidates may contain explicit year mentions in their text (e.g., "In 1838, the Cherokee..."). Annotators cannot be blinded to these. This is an inherent property of historical text; the `period_conform` metadata flag captures the structured date, but textual years remain visible.

2. **Annotator awareness of study hypotheses**: Annotators may know (or infer) that the study investigates BM25 vs Dense and temporal reranking. This could introduce demand characteristics. Mitigation: (a) blind protocol hides retriever identity and scores; (b) shuffled order; (c) no feedback during annotation. Cannot be fully eliminated.

3. **Single-rater v2 labels unvalidated**: The existing v2 export is single-rater (κ=null) and was produced under v1 guidelines. It cannot serve as a reliability baseline for v3.

4. **Date-trap and no-date analyses are descriptive only**: Sample sizes (6 traps, 5 no-date) are too small for significance testing. Report grade distributions and shift magnitudes with uncertainty intervals, not p-values.

---

## 11. Files to Prepare (Pending Approval)

| File | Purpose |
|------|---------|
| `evaluation/build_annotation_pools_v3.py` | Build extended pools with date-trap augmentation |
| `evaluation/validate_annotation_export_v3.py` | Validate both exports against pool |
| `evaluation/merge_annotations_v3.py` | Merge → qrels with topical grades + period_conform |
| `evaluation/compute_agreement_v3.py` | Unweighted + weighted κ, clustered bootstrap |
| `data/annotation_pools_v3.json` | Extended pool (23 queries) |
| `data/annotation_v3_annotator1_stage1.json` | Annotator 1 Stage 1 export |
| `data/annotation_v3_annotator2_stage1.json` | Annotator 2 Stage 1 export |
| `data/annotation_v3_annotator1_stage2.json` | Annotator 1 Stage 2 export |
| `data/annotation_v3_annotator2_stage2.json` | Annotator 2 Stage 2 export |

---

## 12. Approval Checklist

- [ ] Query list approved (23 queries as above, or modified)
- [ ] Date-trap decades approved per query
- [ ] No-date query texts confirmed from qrels_expanded
- [ ] Pool sizes approved (~25-35 per new query)
- [ ] A1 v2 label reusability verified (compare v1 vs v3 guidelines)
- [ ] Annotator 2 availability confirmed
- [ ] Annotator 1 availability for 23 queries (or 13 if v2 reusable) confirmed

**Next step**: Review this proposal. On approval, run pool builder and serve UI.