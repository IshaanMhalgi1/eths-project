# Human Qrels Validation — PILOT (n=10)

**Date**: 2026-09-26
**Status**: **Pilot. Under active investigation. Not a basis for overturning existing findings, and not a basis for confirming them either.**

---

## What this is, and what it is not

This is a **10-query pilot** run to test one question: were the project's term-overlap
ground-truth sets biasing results toward BM25?

It is **not** a replacement eval set. It does not overturn the 90-query
Bonferroni-corrected ablation matrix or the n=88 corpus-span temporal finding.
Those stand as the current best available evidence, under challenge.

**Three confounds in this pilot are already identified and unfixed**, any one of
which alone would be enough to prevent a firm conclusion:

1. **Retriever scores were visible to annotators.** The v1 annotation UI displayed
   BM25/Dense/Hybrid scores on every candidate card, and annotators were not
   instructed to ignore them. This is a plausible anchoring hazard and the most
   likely explanation for the systematic annotator bias documented in §2.
   *Fixed for the re-run* (§7).
2. **2 of the 10 queries had been previously spot-checked** during earlier
   debugging — q5, and q21, a known adversarial case that drew **chance-level
   annotator agreement (κ = −0.012)**. Prior exposure plausibly depressed
   agreement on exactly the queries where agreement was already worst.
   *Fixed for the re-run* (§7).
3. **A pool-construction bug biased every Dense measurement in this pilot against
   Dense.** Documented in §3. This one invalidated the v1 Dense numbers, which
   have been recomputed and corrected below.

Because of (3) in particular, the v1 numbers as first published should not be
relied on. The corrected numbers are in §4–§5.

---

## 1. Inter-Annotator Agreement — WEAK

| Query | n | Agreement | Cohen's κ |
|---|---|---|---|
| q42 Trail of Tears Cherokee removal 1838 | 20 | 75% | +0.573 |
| q9 political news congress 1800 to 1805 | 10 | 80% | +0.512 |
| q3 runaway slave reward advertisement | 20 | 70% | +0.512 |
| q14 shipping port arrivals after 1805 | 9 | 67% | +0.413 |
| q101 agricultural fair prize livestock | 20 | 60% | +0.385 |
| q71 Civil War Fort Sumter 1861 | 20 | 60% | +0.389 |
| q31 Monroe Doctrine foreign policy 1823 | 17 | 59% | +0.357 |
| q1 strayed horse reward advertisement | 18 | 72% | +0.333 |
| q5 obituaries deaths 1806 | 7 | 57% | +0.300 |
| **q21 War of 1812 navy battles** | 17 | **41%** | **−0.012** |
| **OVERALL** | **158** | **63.9%** | **+0.452** |

**Overall κ = 0.452 — the "weak agreement" band (< 0.60).** Flagged rather than
averaged away, per the task spec. Every number in this report is a measurement
*through* a κ=0.452 instrument, and the well-measured contrast is much weaker
than the n=158 total suggests.

### Disagreement structure

| | Count | Share |
|---|---|---|
| Exact agreement | 101 | 63.9% |
| Adjacent (0↔1 or 1↔2) | 48 | 30.4% |
| Extreme (0 vs 2) | 9 | 5.7% |

**94% of disagreements are about gradation, not the relevant/irrelevant boundary.**
This is why §5 switches to graded metrics (nDCG@10, MAP) that consume the raw
0/1/2 labels and need no threshold at all.

### Annotator 2 was systematically more generous

- Mean score: A1 = 0.937, A2 = 1.076 (diff −0.139)
- On the 57 disagreements, **A2 was more generous in 68%** (39 vs 18)
- Per-query relevant-rate gap ranges +29pp (A1 more generous, q5/q31) to −30pp
  (A2 more generous, q71) — real but query-dependent, so a single global
  correction would overfit

**Not corrected.** This is an unquantified contribution to the noise floor, and
confound (1) is a plausible cause.

---

## 2. Resolution Method

**Mean of the two annotators' scores, binarized at ≥1.0** for the binary metrics;
raw means retained for the graded metrics in §5.

Chosen over "both must agree" because a conservative rule would systematically
shrink the relevant set, biasing recall downward in exactly the lexical-bias
direction the pilot exists to probe. No third-annotator tiebreak was available
at n=10.

Per-judgment labels for both annotators are preserved in
`data/qrels_human_annotated_audit.json`, so §5's graded metrics reuse all 158
judgments at full fidelity with no re-annotation.

---

## 3. Pool-Construction Bug (found and corrected during this pilot)

**The v1 candidate pool was effectively BM25's top-20, not the union of all three retrievers' top-20.**

`deduplicate_candidates()` merged BM25 + Dense + Hybrid results and then took the
top-20 after sorting by **raw score**. Score scales are not comparable across
retrievers:

| Retriever | Score range |
|---|---|
| BM25 | ~5–14 |
| Dense | ~0.7 |
| Hybrid (RRF) | ~0.016 |

So the sort placed essentially all BM25 documents first. Dense contributed
almost nothing to the pool it was then evaluated against — and **a document
outside the judged pool can never be found relevant.**

Measured exposure, before and after the fix (retrieved-but-unjudged docs per 100 retrieved):

| Ranker | v1 (buggy pool) | v1 + canonical-ID fix | v2 (union pool) |
|---|---|---|---|
| BM25 | 44 | 0 | 0 |
| Dense | **56** | **7** | — |
| Hybrid | 47 | 0 | — |
| TemporalOnly | 61 | 7 | — |

Two bugs, both fixed:
1. Pool was top-20-of-merged rather than union-of-top-20s
2. Pools are keyed by *canonical* `parent_doc_id`, but retrievers return *raw* `parent_doc_id`, so reprints (11,399 duplicate groups in the corpus) silently counted as misses

The second bug penalized **Dense more than BM25** (56 vs 44 unjudged), i.e. it
biased the headline contrast *against* Dense — which is the opposite direction
from the term-overlap bias. Corrected numbers are below.

**v2 pool composition** (verified in `verify_pool_coverage.py`): 183 candidates,
contributed by BM25 59%, Dense 56%, Hybrid 57%; only 15% found by all three.
Balanced.

---

## 4. ~~Corrected Results — Graded Metrics, No Threshold~~ **INVALID — BUGGY POOL**

> **⚠️ INVALID**: The graded metrics in this section were computed on the v1 candidate pool, which had a **pool-construction bug** making it effectively BM25's top-20 rather than the union of BM25/Dense/Hybrid top-20s. This invalidates every Dense measurement (and by extension Hybrid, Hybrid+Temporal, Dense+Temporal, etc.). The "correction" in the original text only fixed a canonical-ID matching bug, NOT the union-pool bug.

> **Valid alternative**: See §6c (§6d) for metrics on the corrected v2 union pool (single-rater, no reliability estimate). Two-rater metrics await the double-annotation round.

~~nDCG@10 and MAP consume the raw 0/1/2 labels, so no arbitrary binarization is involved. Recall@10 and MRR are shown for continuity and still use the ≥1.0 threshold.

| Ranker | nDCG@10 | MAP | Recall@10 | MRR |
|---|---|---|---|---|
| BM25 | 0.479 | 0.320 | 0.368 | 0.800 |
| **Dense** | **0.490** | **0.307** | **0.348** | **0.900** |
| Hybrid | 0.511 | 0.362 | 0.396 | 0.850 |
| Hybrid+Temporal | 0.482 | 0.328 | 0.362 | 0.775 |
| Hybrid+Metadata | 0.511 | 0.362 | 0.396 | 0.850 |
| Final | 0.514 | 0.351 | 0.416 | 0.775 |
| BM25+Temporal | 0.448 | 0.297 | 0.351 | 0.725 |
| Dense+Temporal | 0.494 | 0.294 | 0.339 | 0.900 |
| TemporalOnly | 0.398 | 0.270 | 0.318 | 0.725 |
| MetadataOnly | 0.479 | 0.320 | 0.368 | 0.800 |~~

---

## 5. ~~Paired Bootstrap CIs on Every Contrast~~ **INVALID — BUGGY POOL**

> **⚠️ INVALID**: All bootstrap CIs in this section derive from the buggy-pool metrics in §4. They do not reflect valid uncertainty estimates for the corrected pool.

~~Paired design: each resample draws queries with replacement and computes both rankers' metric on the *same* resample, then takes the difference. n = 10 queries, 20,000 resamples, 95% CI. `P(A>B)` is reported because it degrades more gracefully than a p-value when the interval spans zero.

### nDCG@10

| Contrast | Δ | 95% CI | P(A>B) | Excludes 0? | MDE |
|---|---|---|---|---|---|
| BM25 vs Dense | −0.011 | [−0.187, +0.153] | 0.45 | no | 0.291 |
| Temporal gain over Hybrid | −0.028 | [−0.063, +0.003] | 0.04 | no | 0.056 |
| Temporal gain over BM25 | +0.003 | [−0.048, +0.076] | 0.51 | no | 0.108 |
| Final vs BM25 | +0.035 | [−0.012, +0.098] | 0.90 | no | 0.097 |
| Hybrid+Temporal vs TemporalOnly | +0.085 | [−0.009, +0.206] | 0.93 | no | 0.190 |
| BM25+Temporal vs Hybrid+Temporal | −0.034 | [−0.114, +0.013] | 0.20 | no | 0.120 |
| Hybrid vs BM25 | +0.032 | [−0.013, +0.095] | 0.85 | no | 0.097 |
| Dense vs Hybrid | −0.020 | [−0.168, +0.146] | 0.39 | no | 0.269 |

### MAP

| Contrast | Δ | 95% CI | P(A>B) | Excludes 0? |
|---|---|---|---|---|
| BM25 vs Dense | +0.013 | [−0.140, +0.148] | 0.58 | no |
| Temporal gain over Hybrid | −0.034 | [−0.103, +0.018] | 0.14 | no |
| Temporal gain over BM25 | +0.008 | [−0.079, +0.100] | 0.57 | no |
| Final vs BM25 | +0.031 | [−0.028, +0.108] | 0.78 | no |
| Hybrid+Temporal vs TemporalOnly | +0.058 | [−0.010, +0.142] | 0.93 | no |
| BM25+Temporal vs Hybrid+Temporal | −0.031 | [−0.106, +0.016] | 0.19 | no |
| Hybrid vs BM25 | +0.042 | [−0.016, +0.117] | 0.88 | no |
| Dense vs Hybrid | −0.055 | [−0.180, +0.088] | 0.22 | no |

### **No contrast on either metric has a CI that excludes zero.**

That is the primary result, and it cuts against both readings:

- It does **not** support "BM25 dominates Dense." BM25−Dense is −0.011 nDCG with a CI spanning ±0.17.
- It also does **not** support "Dense beats BM25." Same interval.
- The honest statement is **BM25 and Dense are not distinguishable at n=10.**

### Power statement

MDE (minimum detectable difference at 80% power, α=0.05, paired normal approximation) is **0.291 nDCG for BM25 vs Dense** and 0.269 for Dense vs Hybrid. With 10 queries, differences below roughly 0.1–0.2 nDCG are simply unmeasurable. A non-significant result here is **not** evidence of no effect.

The one contrast that is comparatively well-powered is **Temporal gain over Hybrid** (MDE 0.056, because temporal only alters 7 of 10 queries and the per-query delta is low-variance). Its CI is [−0.063, +0.003] — it sits just inside zero, with P(gain) = 0.04. So the pilot is *reasonably* powered for the temporal effect and sees **no gain, with weak evidence of a small harm**. It does not show a gain, but it is not the right instrument to rule one out either.~~

---

## 6. Qrels Overlap — Raw Counts

Previously reported as "micro-Jaccard 0.08" without intermediate counts. Using
corpus-matched term-overlap qrels (the construction the ablations actually used):

| Query | \|H\| | \|T\| | \|H∩T\| | \|H∪T\| | Jaccard |
|---|---|---|---|---|---|
| q5 | 3 | 5 | 0 | 8 | 0.000 |
| q9 | 9 | 5 | 1 | 13 | 0.077 |
| q14 | 6 | 5 | 0 | 11 | 0.000 |
| q21 | 4 | 5 | 0 | 9 | 0.000 |
| q31 | 6 | 5 | 0 | 11 | 0.000 |
| q42 | 8 | 5 | 1 | 12 | 0.083 |
| q71 | 13 | 5 | 2 | 16 | 0.125 |
| q1 | 15 | 5 | 3 | 17 | 0.176 |
| q3 | 14 | 5 | 2 | 17 | 0.118 |
| q101 | 12 | 5 | 1 | 16 | 0.062 |
| **TOTAL** | **90** | **50** | **10** | **130** | **0.077** |

**Micro-Jaccard = 10 / 130 = 0.077.** The figure is a **small numerator** (10
shared documents out of 140 judgments), not a large-denominator artifact.

**4 of 10 queries have zero overlap.** Maximum per-query overlap is 3 documents (q1).

The human qrels are also markedly broader: 90 relevant vs 50, i.e. **1.8× as
many**. Expected, since annotators could mark partial relevance and the pool ran
deeper than 5 — but it means the two qrels differ in breadth as well as content.

**What this does and does not show.** Low overlap establishes that the two qrels
measure different things. It is *necessary but not sufficient* evidence that the
term-overlap qrels are wrong: two annotators at κ=0.45 would also produce a
low-overlap set. The overlap statistic cannot settle which qrels are right, and
this pilot's own weak agreement is exactly why.

---

## 6b. CORRECTION - the term-overlap qrels are a truncated top-5 list

Discovered while validating the first v2 export. This materially weakens
Section 6 and should be read before it.

**Every term-overlap qrel set is hard-capped at exactly 5 relevant documents.**

| File | Queries | Relevant-docs-per-query distribution |
|---|---|---|
| `qrels_small.json` | 19 | `{5: 19}` |
| `qrels_expanded.json` | 108 | `{5: 88, 0: 20}` |
| `qrels_original.json` | 20 | `{5: 20}` |

A reference that returns exactly 5 documents for every query is a **top-5
truncation of a term-overlap ranking**, not a complete relevance judgment.

> **Updated 2026-09-28.** `qrels_expanded.json` previously held 110 entries with
> distribution `{5: 88, 1: 2, 0: 20}`. The two single-reference queries were
> **`q89` ("women suffrage movement 1870s") and `q98` ("bicycle craze
> transportation 1880s")**, and both have been **removed**. They are `range`-type
> queries with no parseable year, so qrel generation fell back to raw term overlap
> and labelled documents dated **1802–1867** — references that cannot be correct
> for 1870s/1880s topics, and which cannot be repaired now that the corpus is
> understood to end at 1869. The corpus had been believed to span 1800–1900; it
> spans **1800–1869** (see `CORPUS_COVERAGE_FINDINGS.md`). The scored query set
> is therefore **88 of 108 entries**, uniformly `{5: 88}`.

**Consequences.**

1. **Section 6's Jaccard figure is not a valid measurement.** Low overlap
   between a top-5 list and a pool of 7-30 candidates per query is close to
   arithmetic necessity, not evidence of pool failure. Section 6 correctly
   declined to call the term-overlap qrels *wrong*, but it leaned on the
   number as though it were informative about pool quality. It is not.
2. **The reference is corpus-dependent in a way that changes its answer.**
   For the 19 queries present in both files, `qrels_small` and
   `qrels_expanded` share almost nothing. q1 is `train_1707/1761/916/917/918`
   under the small corpus and `train_1586/3754/3848/3849/86158` under the
   expanded one. Any comparison must state which corpus it used.
3. **20 of the 108 expanded queries have zero reference documents**, so the
   reference is silent on them and cannot validate anything for those queries.
   Eighteen of the twenty are 1870s–1890s queries that no document in an
   1800–1869 corpus could satisfy; the remaining two are `q28` and `q36`.
   A further two queries (`q89`, `q98`) carried *wrong* references rather than
   none, and have been removed.

**Recomputed with the correct per-query reference** (v2 pool, each query
matched to the file for its declared corpus): Jaccard = 10/223 = **0.045**,
with 5/10 queries at zero overlap. The apparent drop from 0.077 to 0.045 is a
corpus-assignment correction, **not** a finding.

**What survives.** The conclusion of Section 6 that the two qrels measure
different things is unaffected, and is if anything strengthened. What does
*not* survive is any inference from the magnitude of the overlap about which
qrels are better. The term-overlap qrels cannot serve as an external gold
standard for the human labels: they are truncated, corpus-dependent, and
silent on 20 queries. Human agreement is therefore the *only* available
reliability signal, which raises the cost of not yet having annotator 2.

---

## 6c. Annotator 1 v2 labels received - the pool carries real signal

Annotator 1 completed all 10 blind queries. Validated before use
(`evaluation/validate_annotation_export.py`): 183/183 candidates labeled, every
`canonical_parent_doc_id` matches the pool exactly, zero blind-protocol
leakage, and all three grade buttons used (0=86, 1=45, 2=52).

Judged-relevance rate (partial counts as relevant) by each retriever's own
rank within each query:

| Retriever | rank 1-5 | 6-10 | 11-20 | all |
|---|---|---|---|---|
| BM25 | 72% (n=50) | 50% (n=38) | 20% (n=20) | 55% (n=108) |
| Dense | 67% (n=45) | 60% (n=30) | 44% (n=27) | 59% (n=102) |
| Hybrid | 72% (n=50) | 46% (n=35) | 20% (n=20) | 53% (n=105) |

**This is the substantive positive result so far.** All three retrievers show
a monotone decline from top-ranked to bottom-ranked candidates, so the blind
pool is not noise: annotators are finding relevance where the retrievers put
it. BM25 and Hybrid fall steeply (72% to 20%); Dense is notably flatter
(67% to 44%), consistent with Dense spreading relevance more diffusely.

**Per-query relevant-share ranges from 27% to 100%**, so the queries are not
uniformly easy. Two are flagged:

- **q10 (n=7, 100% relevant)** - every candidate judged relevant. Too thin to
  support a metric, and the perfect rate suggests either a genuinely easy
  query or a rushed pass.
- **q14 (n=9, 0% grade-2, 44% partial)** - also below the 10-candidate floor.

Neither can carry meaningful nDCG@10. Both should be reported with that
caveat or replaced.

**This is one annotator and is not an agreement result.** No kappa can be
computed until annotator 2's blind export arrives.

---

## 6d. v2 outcome: SINGLE RATER, no reliability estimate

**Annotator 2 is unavailable.** The v2 re-annotation will therefore never
produce an inter-annotator kappa. This is a permanent property of the
dataset, not a pending step, and it changes what may be claimed.

Built via `evaluation/build_singlerater_qrels.py` →
`data/qrels_human_annotated_v2_singlerater{,_audit}.json`. Graded labels are
preserved verbatim; `cohen_kappa` and `percent_agreement` are `null` by
construction. No second rater was invented, imputed, or simulated.

**Retrieval metrics on the single-rater v2 labels** (n=10, graded, no threshold):

| Ranker | nDCG@10 | MAP | Recall@10 | MRR |
|---|---|---|---|---|
| BM25 | 0.498 | 0.351 | 0.401 | 0.733 |
| Dense | 0.421 | 0.280 | 0.340 | 0.900 |
| Hybrid | **0.529** | 0.351 | 0.404 | 0.817 |
| Hybrid+Temporal | 0.502 | 0.327 | 0.364 | 0.783 |
| Final | 0.520 | 0.349 | 0.401 | 0.783 |
| BM25+Temporal | 0.490 | 0.335 | 0.386 | 0.733 |
| Dense+Temporal | 0.426 | 0.290 | 0.347 | 0.900 |
| TemporalOnly | 0.439 | 0.292 | 0.322 | 0.783 |

**No contrast on either metric has a CI excluding zero.** Two nDCG intervals
touch zero at the boundary (Final vs BM25 [+0.000, +0.049]; Hybrid vs BM25
[+0.000, +0.078]), and one is consistently negative (BM25+Temporal vs
Hybrid+Temporal [−0.036, +0.000], P(A>B)=0.00). None is significant at n=10.

**The BM25-vs-Dense contrast changed sign between v1 and v2**: −0.011 (v1) →
+0.077 (v2). Two independent changes — a rebuilt pool and a new rater — moved
a headline contrast across zero. That instability is itself the finding: at
n=10 with no reliability estimate, the direction of this contrast is not
measurable. It should not be cited in either direction.

**Pooling exposure** (retrieved-but-unjudged in top-10 per 100): BM25 0,
Hybrid 0, Dense 4, Hybrid+Temporal 4, BM25+Temporal 4, Dense+Temporal 4,
TemporalOnly 7, Final 1. Better than v1 (Dense was 7) but non-zero for the
temporal variants, which rerank outside the top-20 union pool. Their numbers
are measured against incompletely judged lists.

### The only available substitute for a second rater

`evaluation/singlerater_consistency.py` checks for specific rater failure
modes. This is **weaker than agreement and cannot be presented as it.**

- **Straight-lining:** 0/10 queries assigned a single repeated grade; 9/10 use
  all three levels. Pass.
- **Display-position effect:** order is shuffled (PRNG port verified
  bit-for-bit against `index.html` via node). Comparing each query's own
  early half to its own late half — which holds pool size fixed, unlike raw
  position bands — gives a mean of **+16.4pp** favouring earlier cards, in
  7/10 queries. Exact two-sided sign test **p = 0.344**, so this is
  *suggestive, not demonstrated*. The raw band comparison (+29.5pp) is
  confounded by pool sizes ranging 7–30 and should not be quoted.
- **Notes:** 0/183 written. Not a defect for a forced-choice scale, but it
  removes the qualitative record that would let a reviewer audit borderline
  calls.

**What this cannot do.** A single rater can be *consistently* wrong in ways
none of these checks detect — a stable but mistaken reading of "relevant"
passes all three. These results support the statement **"no gross rater
failure detected"** and nothing stronger. They are not agreement, not kappa,
and not validation.

---

## 7. Re-Run Preparation (ready, not yet annotated)

All four pre-conditions are in place:

| Fix | Status |
|---|---|
| **Retriever scores hidden** | UI rebuilt. Scores removed from candidate rendering; `retriever_scores` stripped from the served `annotation_pools.json` entirely (verified: 0 occurrences). Retained only in `annotation_pools_with_scores.json`, explicitly not for annotators. Candidate order is now shuffled with a stable per-(query, annotator) seed, and pool construction round-robins the three retrievers so display order encodes no ranking. Blind-mode banner added. |
| **Fresh queries replace spot-checked ones** | q5 → **q10** "tax land assessment 1804 to 1808"; q21 → **q33** "Erie Canal completion 1825". Both verified absent from all reports and analysis scripts. |
| **Pool bug fixed** | Union-of-top-20s pooling; canonical-ID matching. Retriever contribution now 59/56/57%. |
| **Graded metrics** | nDCG@10 + MAP implemented on raw labels, removing threshold arbitrariness. Applies to the existing 158 judgments with no re-annotation. |

**Note on scope:** the UI fix changes the instrument for *all* queries, not just
the two replacements. Re-annotating only q10 and q33 would leave 8 queries judged
under the old, score-visible UI — a mixed-instrument qrels set, which is worse
than either uniform version. **Recommend re-annotating all 10** (~183 candidates)
with the blind UI. At the observed ~20 min/annotator pace that is roughly an hour
each.

To run: `cd eths/data/annotation && python -m http.server 8080` → http://localhost:8080

---

## 8. Status of Each Headline Finding

| Finding (term-overlap qrels, **n=88** as of 2026-09-28) | Pilot status |
|---|---|
| BM25 dominates Dense (R@10 0.275 vs 0.070) | **Unresolved.** Pilot cannot distinguish them (Δ nDCG −0.011, CI ±0.17). Pilot provides no support for dominance and no support against it. Underpowered for a 0.3 nDCG effect. **Additionally: the Dense retriever is now verified sound** (`evaluation/sanity_dense.py`), so the gap is an evaluation artifact rather than a retriever defect. |
| Temporal reranking significantly positive (β=0.5, p<0.05) | **Unresolved, mildly concerning — and now claim-narrowed.** On the corrected 70-year corpus the measured effect is +0.178 MRR over the hybrid base (p<0.001) but **only +0.056 MRR over BM25 (p=0.20)**, i.e. it *ties* BM25 rather than beating it. The report's headline was weakened accordingly. Pilot's best-powered contrast shows Δ nDCG −0.028, CI [−0.063, +0.003], P(gain)=0.04. |
| Metadata contributes nothing | **Unaffected.** Was always a no-op (unpopulated fields), in both qrels types. Replicates trivially; carries no evidential weight either way. |
| Hybrid RRF helps small corpus, equals BM25 expanded | **Unresolved, and partly a configuration artifact.** The "equals BM25" result on the expanded corpus is because `alpha=1.0` makes the Hybrid ranker pure BM25 by configuration — verified behaviourally, identical top-50 on 88/88 queries. Hybrid vs BM25 pilot contrast Δ nDCG +0.032, CI [−0.013, +0.095]. |
| Bonferroni: Dense worse than all others | **Unresolved.** Same instrument as the BM25/Dense contrast; inherits its MDE of 0.291. **Superseded 2026-09-28 (twice):** this is no longer the *only* Bonferroni survivor, and the test is now run over **behavioural equivalence classes** rather than 45 ranker-label pairs — 6 classes on n=88, 15 class contrasts, of which **14 survive**. The Dense deficit itself is unchanged and remains the most contaminated by the rank-5 truncation asymmetry. The temporal findings are the ones that survive *every* check (query bootstrap, decade-cluster bootstrap, sign test): **+0.0977 R@10, 95% cluster CI [+0.067, +0.138]**. Note that `TemporalOnly` (content-blind) is a **distinct class in the winning set** beating BM25 by the identical margin — so the larger survivor set strengthens the date-alignment confound rather than weakening it. |

**Nothing in this pilot justifies withdrawing an 88-query Bonferroni-corrected
result.** What it justifies is continuing to treat the term-overlap qrels as an
open methodological question, which is how it is now flagged in
`ABLATION_MATRIX_REPORT_V3.md`, `TEMPORAL_RERANKING_FINDING_REPORT.md`, and
`README.md`.

---

## 9. Limitations

1. **κ = 0.452 is weak.** The measurement instrument is unreliable by
   conventional standards. Everything here is reported through that noise.
2. **q21 κ = −0.012** — chance agreement, on a previously-spot-checked query.
   This is the single query most compromised by confound (2).
3. **n = 10** (7 temporal, 3 small-corpus). MDE 0.27–0.29 nDCG on the
   BM25/Dense contrast. No result here is statistically significant.
4. **Pooling inflates absolute numbers.** Pools are built from retriever output
   and evaluated on the same retrievers. Bias applies roughly symmetrically to
   BM25 and Dense in v2 (59% vs 56% pool contribution), so *contrasts* remain
   interpretable, but absolute MRR/nDCG values (0.3–0.9) are not comparable to
   term-overlap-qrels values as quality levels.
5. **Annotators saw retriever scores** (confound 1) — the likeliest cause of the
   generosity bias; uncontrolled.
6. **Annotator generosity bias uncorrected** — no calibration applied.
7. **2 of 10 queries previously spot-checked** (confound 2) — not caught before
   pool construction; both are among the noisiest queries.
8. **Binarization threshold arbitrary** for Recall@10/MRR — this is why §4/§5 lead
   with nDCG@10 and MAP. The threshold analysis is retained in
   `evaluation/run_human_qrels_eval.py` output and shows the BM25/Dense sign flips
   at thresholds ≥1.5, another reason not to read a direction into it.
9. **v1 Dense numbers were invalid** (§3) and are superseded by §4–§5.

---

## 10. Recommended Next Steps

1. **The v2 qrels are single-rater and must be labelled that way everywhere.**
   There is no reliability estimate and none can be manufactured. Any table,
   figure, or sentence citing `qrels_human_annotated_v2_singlerater.json`
   should say "single rater, no agreement estimate". This is now the binding
   constraint on the whole investigation, not a missing step.
2. **Do not cite a direction for BM25 vs Dense.** The contrast moved
   −0.011 (v1) → +0.077 (v2) across a pool rebuild and a rater change (§6d).
   Neither sign is established. Same for every other contrast here: all
   intervals span zero at n=10.
3. **A second rater is the only fix, and it is worth scheduling.** Nothing
   else recovers a reliability estimate. If a second annotator ever becomes
   available, re-running the 183 judgments takes about an hour and yields the
   kappa this study was designed around.
4. **Investigate the primacy signal before trusting the labels further**
   (§6d). +16.4pp early-vs-late within query at p=0.344 is not significant,
   but it is the one threat the single-rater design cannot rule out. A
   follow-up round should present candidates in randomized blocks with
   position explicitly logged, which would settle it.
5. **Treat the term-overlap qrels as unsuitable as a gold standard** (§6b) —
   truncated at 5, corpus-dependent, empty for 20/108 queries.
6. **Report graded metrics by default.** nDCG@10 and MAP on raw labels are
   implemented (`evaluation/paired_bootstrap_graded.py`) and remove the
   threshold problem without new annotation.
7. **Pool-construction bug (§3) remains the higher-priority finding.** Audited
   for the main pipeline in `AUDIT_RAW_SCORE_MERGE.md`, which is clean.
8. **Reconsider q10 and q14** (§6c) — 7 and 9 candidates, below the floor for
   a stable nDCG@10. Replace them or report them excluded.
9. **Do not re-tune anything on n=10.** A defensible BM25-vs-Dense verdict
   needs n≈50+ and a reliability estimate. This pilot settles nothing.

---

## Files

| File | Contents |
|---|---|
| `evaluation/validate_annotation_export.py` | **Run before any merge**: pool-generation match, ID alignment, completeness, blind-leak check |
| `evaluation/build_singlerater_qrels.py` | Builds the single-rater v2 qrels; sets kappa/agreement to `null` rather than imputing them |
| `evaluation/singlerater_consistency.py` | §6d failure-mode checks: straight-lining, within-query position effect (sign-tested), notes usage |
| `evaluation/analyze_v2_single_annotator.py` | §6c rank-band and per-query profile from a single annotator's export |
| `evaluation/compare_pool_generations.py` | v1-vs-v2 pool comparison against the term-overlap reference (limited by §6b) |
| `evaluation/paired_bootstrap_graded.py` | **Primary analysis**: graded nDCG@10/MAP + paired bootstrap CIs. `HUMAN_QRELS`/`HUMAN_AUDIT` env vars select the qrels; output is tagged per source |
| `evaluation/human_qrels_graded_metrics_v1_tw_orater_BUGGY_POOL.json` | Per-query v1 metrics (two-rater) — **INVALID: buggy pool** |
| `evaluation/human_qrels_graded_metrics_v2_singlerater.json` | Per-query v2 metrics (single-rater) |
| `data/qrels_human_annotated_v2_singlerater.json` | **Single-rater v2 qrels. No kappa.** |
| `evaluation/verify_pool_coverage.py` | Per-retriever pool contribution audit |
| `evaluation/qrels_overlap_recount.py` | Jaccard with full intermediate counts (§6) |
| `evaluation/build_annotation_pools.py` | v2 blind pool builder (union pooling, round-robin order) |
| `evaluation/check_annotator_bias.py` | Score distributions, disagreement magnitude, generosity asymmetry |
| `evaluation/check_parser_on_human_queries.py` | Temporal parser verification (7/7 correct) |
| `evaluation/merge_annotations.py` | Agreement + qrels construction. Refuses mismatched pools; writes `_v2`-suffixed outputs |
| `data/annotation_v2_annotator1.json` | **Annotator 1 blind export, 183/183, validated** |
| `data/annotation_results_v1_annotator1.json` | v1 annotator-1 labels, reconstructed from the audit file |
| `data/qrels_human_annotated.json` | Binarized v1 qrels (≥1.0 threshold) |
| `data/qrels_human_annotated_audit.json` | Per-judgment A1/A2 labels, per-query κ, disagreements |
| `data/annotation_pools.json` | **v2 blind pools** (no retriever scores), 183 candidates |
| `data/annotation_pools_with_scores.json` | Scored sidecar — **not for annotators** |
| `data/annotation/index.html` | Blind annotation UI |
| `ANNOTATOR_GUIDELINES.md` | Guidelines (v1; did not forbid consulting retriever scores — needs the blind-mode clause added) |
| `evaluation/human_qrels_graded_metrics.json` | Per-query graded metrics |
