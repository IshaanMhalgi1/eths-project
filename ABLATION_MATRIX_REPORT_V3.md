# ETHS Full Ablation Matrix Report (v3 — 70-year corpus, n=87)

> ## ⚠️ CORPUS CORRECTION — the expanded corpus spans 1800–1869, not 1800–1900
>
> Earlier versions of this report described a **100-year (1800–1900)** corpus.
> That was wrong. The indexed corpus contains **no documents dated 1870 or
> later**; it spans **1800–1869 (70 years)**.
>
> **Cause.** `preprocessing/preprocess_expanded.py` selected documents in
> ascending decade order and then applied a single global cap:
> `if len(all_chunks) >= MAX_CHUNKS: break`. The corpus filled while processing
> the 1860s, the break fired, and the 1870s onward were never built. The
> upstream dataset was not the limit: streaming
> `Bhawna/ChroniclingAmericaQA` shows **273,010 documents dated 1870+**,
> including 58,998 in the 1870s — more than the entire built corpus.
>
> **Why nothing caught it.** The build's coverage check iterated only decades
> that appeared in its output. A decade with zero documents is absent from that
> structure, so it could never be reported as missing. The build reported a
> clean summary.
>
> **Status.** The root cause is **fixed** in `preprocessing/preprocess_expanded.py`
> (per-decade chunk budget instead of a global break; targets scaled to fit
> `MAX_CHUNKS`; coverage validation over *expected* decades, aborting rather
> than writing a short corpus). The corpus has **not** been rebuilt. Verified:
> a dry run of the fixed allocation (`evaluation/dryrun_decade_allocation.py`)
> gives all seven in-range decades a non-zero budget.
>
> **Consequence for this report.** Every "100-year" and "1800–1900" claim
> previously made here is out of scope. Corpus-span comparisons in §Findings 5
> now contrast a **10-year** corpus against a **70-year** corpus, not 100.
>
> Full analysis: `CORPUS_COVERAGE_FINDINGS.md`.

> ## ⚠️ QUERY-SET CORRECTION — n=90 → n=87, and three queries removed
>
> `q89` ("women suffrage movement 1870s"), `q98` ("bicycle craze transportation
> 1880s") and `q57` ("Manifest Destiny Polk administration") were **removed**
> from `data/qrels_expanded.json`.
>
> **q89 / q98** are `range`-type queries with no parseable year, so qrel
> generation fell back to raw term-overlap matching. Both were labelled against
> documents dated **1802–1867** — references that are *temporally impossible*
> for 1870s/1880s topics. With the corpus understood to end at 1869, these labels
> cannot be repaired by regeneration; the queries have no satisfiable reference
> in this corpus.
>
> **q57** is a broken entry for a different reason. Its five references are
> dated **1829–1839**, every one predating Manifest Destiny (1843–1853) and the
> Polk administration (1845–49) by 4–14 years, and inspection shows they are
> Jackson-era partisan polemic that matched on the token *"administration"* — the
> query and its reference set contradict each other, so no system can be said to
> answer it correctly. **Hand-correcting was measured and rejected**
> (`evaluation/q57_disposition.py`): scoping the reference to the era drops q57's
> own Recall@10 to **0.0000**, because the era-appropriate documents are not
> reachable by the term matching that built the set. A "correction" would have
> manufactured a reference no retriever could satisfy. The query is legitimate and
> should return in the human-qrels round; its reference set is not repairable
> without a human relevance judgment.
>
> All metrics and confidence intervals in this report were **regenerated on
> n=87** (87 queries with references, from 107 file entries). The remaining 20
> entries carry no references and are filtered at evaluation time.
>
> **Effect on conclusions: none.** The headline temporal effect moves from
> +0.0977 to **+0.0989** R@10 — within rounding — and all 14 class-level
> survivors, the 6 equivalence classes and the 4 K-sweep depths are unchanged.
> Evidence: `evaluation/measure_qrel_exclusion.py`,
> `evaluation/q57_disposition.py`.

> ## ⚠️ CONFIGURATION DEFECT — "Hybrid" is pure BM25 on this corpus
>
> `CORPUS_CONFIG['expanded']['hybrid']['alpha'] = 1.0`
> (`evaluation/ablation_rankers.py`). In this codebase α=1.0 assigns **full
> weight to BM25 and zero to dense**. The expanded `Hybrid` row is therefore
> **not a hybrid ranker**.
>
> This was verified behaviourally, not inferred from matching scores:
> `evaluation/check_ranker_distinctness.py` compares ranked document lists
> directly and finds **BM25 and Hybrid produce identical top-50 output on
> 88/88 queries**. The `Hybrid` row is BM25 under a different name, so
> "Hybrid = BM25 on expanded" in §Findings 2 is not a null result — it is a
> property of the configuration.
>
> **This is the same root mechanism as the convergence noted in §Findings 3.**
> α=1.0 makes the "hybrid" base pure BM25; combined with the β=0.5 z-score
> dominance documented in `AUDIT_RAW_SCORE_MERGE.md`, the base retriever
> becomes a tiebreaker. See the expanded convergence note in §Findings 3 for
> the linked mechanism.

> ## ⚠️ HEADLINE LIMITATION — qrels are truncated at rank 5
>
> **Recall@10/MRR throughout this project is a floor, since qrels cannot credit
> a document beyond rank 5 for any method.**
>
> The ground truth behind every number in this report comes from term-overlap
> matching that returns **exactly 5 relevant documents per query**. Those 5 are
> the *top 5 of a term-overlap ranking*, not a complete relevance judgment. Any
> genuinely relevant document a method retrieves that falls outside the
> reference's top 5 is **invisible to the metric** and can never earn credit.
>
> Three consequences, all applying to the absolute values below:
>
> 1. Every Recall@10 and MRR figure here is a **lower bound**. True recall is
>    ≥ reported recall by an unknown margin.
> 2. The gap is **method-dependent in an unmeasured way**. A method whose
>    strong results sit deeper in its ranking is penalised relative to one
>    concentrated near the top, purely because of where the reference chose to
>    truncate. This biases method *comparison*, not just absolute level.
> 3. MRR is the most exposed: a method that places a truly relevant document at
>    rank 1 which the reference did not include scores **MRR = 0**.
>
> This is a **distinct and more fundamental** problem than the lexical-bias
> caveat elsewhere in this file. Lexical bias would make the reference
> *systematically skewed*; truncation makes it *systematically incomplete*.
> It cannot be repaired by reweighting — the reference must be regenerated
> without a top-K cut.
>
> Evidence: `evaluation/check_n90_membership.py`.
> Full analysis: `HUMAN_QRELS_VALIDATION.md` §6b.
>
> **Relative comparisons between methods on the same qrels remain broadly
> meaningful** — every method is equally unable to credit documents past the
> cut. But the depth-sensitivity in (2) means relative claims about
> depth-sensitive rerankers (the temporal variants in particular) should be
> treated as provisional.

### Confirmed: what the cap does and does not invalidate

**Confirmed — the cap is a shared reference, so no method is scored against a
different yardstick than its competitors.** All methods in a given corpus are
evaluated against the *same* fixed 5-document reference, and no method can earn
credit for a document outside that set. What follows from this is narrow: the
cap cannot be the reason one method is credited for a document a competitor is
not.

**It does NOT follow that within-corpus *ordering* is therefore safe.** A shared
reference removes one source of differential treatment; it does not establish
that the resulting ordering reflects true retrieval quality. The two statements
are compatible, and conflating them is the error this section exists to prevent.
Whether any given within-corpus ordering survives the cap is **not determinable
from a top-5-truncated reference**, and is treated as unresolved below rather
than as safe. Cross-corpus comparison of absolute magnitudes is additionally
*not* safe, because the two corpora do not have identical
reference-reachability (§ below).

**NOT confirmed — the cap does not penalise all methods equally.** The premise
that "all methods face the same 5-doc ceiling" is true of the *reference* but
false of the *effective penalty*. The cap bites in proportion to how much of the
reference a given retriever can actually surface, and that differs sharply by
method. Measured on the 70-year corpus
(`evaluation/cap_severity_by_corpus.py`):

| Retriever | reference docs reachable in its own top-20 | uncredited docs in top-20 |
|---|---|---|
| BM25 | 1.80 / 4.91 (**37%**) | 18.20 |
| Dense | 0.56 / 4.91 (**11%**) | 19.44 |

Dense can surface only **11%** of the reference documents BM25 surfaces at 37%.
Because recall@10 is computed over exactly those documents, **Dense's measured
recall is depressed by truncation far more than BM25's is.** The reported
BM25-over-Dense gap is therefore **inflated by an unknown amount, and whether it
survives at all is not determinable from a top-5-truncated reference.**

Two things must not be claimed here:

- **Not** that the gap is an overestimate whose sign is safely preserved.
  Establishing the *direction* of the truncation effect would require knowing
  what lies beyond rank 5, which is exactly what a truncated reference cannot
  tell us. The reachability figures show that the measured gap is *sensitive to*
  truncation; they do not pin the sign of the uncapped gap.
- **Not** that the truncation asymmetry runs only in BM25's favour. It plausibly
  does, since the project documents that term-overlap ground truth favours
  lexical matching — but that is a separate argument resting on a separate
> confound, and the combination leaves reversal **open** rather than excluded.

Practical consequence: the BM25-over-Dense ordering in this report should be read
as **unconfirmed with a known positive confound**, not as a finding with a
merely inflated magnitude.

The same mechanism applies within the temporal family, which is why depth-
sensitive rerankers are flagged as provisional above: a ranker whose value lies
in promoting documents from deep in the list is penalised by a reference that
only describes five documents, and the size of that penalty is not measured
anywhere in this report.

### Confirmed: the cap applies to both corpora at the same value

| Corpus | Evaluated queries | Reference size per query | Capped at 5 |
|---|---|---|---|
| 10-year (1800–1810) | 19 | `{5: 19}` | **19/19 (100%)** |
| 70-year (1800–1869) | 88 | `{5: 88}` | **88/88 (100%)** |

Both are hard-capped at 5. (The earlier n=90 expanded set contained two
single-reference queries; both were q89/q98, now removed, so the expanded set is
uniformly `{5: 88}`.)

**But the cap is not equally *binding*.** Fraction of the reference each
retriever can reach in its own top-20:

| Retriever | 10-year | 70-year | Change |
|---|---|---|---|
| BM25 | 41% | 37% | −4pp |
| Dense | 22% | 11% | **−11pp (halved)** |

For BM25 the cap is only mildly more binding in the larger corpus, so
corpus-span contrasts built on BM25 (the basis of the temporal finding) are
**less differentially confounded by truncation than the Dense contrasts, but not
thereby clean.** A smaller measured difference in reachability bounds the
*differential* severity between corpora; it does not establish that the absolute
effect is zero within either corpus. The BM25 corpus-span contrasts therefore
remain **subject to the same unresolvable question as any other claim in this
report**: whether the observed ordering survives the cap is not determinable
from a top-5-truncated reference. For Dense the reference becomes twice as hard
to reach, so `Dense+Temporal` and Dense-vs-BM25 contrasts in the 70-year corpus
carry a **larger, and specifically method-asymmetric, confound**.

**Limit of this measurement.** Reachability shows how hard the reference is to
*find*. It cannot show how many genuinely relevant documents exist beyond the
rank-5 cut — that is unknowable from a truncated reference by construction, and
it is the same unknowability that prevents signing the bias above. So these
figures bound the *severity* of the cap, not its sign and not its full effect.

> **📋 OPEN INVESTIGATION — an n=10 human-annotated pilot is questioning the
> qrels-driven findings below.**
>
> A small human-annotated check (`HUMAN_QRELS_VALIDATION.md`, 2026-09-26) was
> run to test whether the term-overlap ground truth used throughout this report
> biases results toward BM25. On those 10 queries the BM25-over-Dense gap did
> not reproduce, which raises a legitimate question about §Findings 1–3 below.
>
> **The pilot is not sufficient to overturn this report and is not being
> treated as if it does.** It has known confounds, all identified:
> - **Retriever scores were visible to annotators** in the annotation UI, a
>   plausible anchoring hazard; the UI has since been rebuilt to hide them.
> - **2 of the 10 queries (q5, q21) had been previously spot-checked** during
>   earlier debugging — including q21, a known adversarial case that drew
>   chance-level annotator agreement (κ = −0.012).
> - **n = 10 with κ = 0.452** overall; underpowered by construction.
>
> The pilot is being redone (fresh queries, scores hidden, graded metrics
> instead of thresholded binarization) before any conclusion is drawn. Until
> then, treat the 88-query Bonferroni-corrected results below as **the current
> best available evidence, under active challenge** — not as settled, and not
> as refuted.
>
> **Unaffected by this investigation:** the scoped-index construction, the
> sanity check, the fetch-size standardization, and the multiple-comparisons
> methodology. Those are method, not measurement, and stand as written.
>
> **⚠️ SEPARATE FINDING — the `*+Temporal` rows are mis-calibrated.** An audit
> (`AUDIT_RAW_SCORE_MERGE.md`) found the temporal adjustment is scaled by an
> RRF-scale constant (`dense_std` = 0.005126) but added to bases whose score
> spread differs by ~10×. For the RRF-based rankers the adjustment's dynamic
> range **exceeds** the base's (ratio **1.34**), so ordering is effectively by
> temporal alone with the base retriever as a tiebreaker. For `Dense+Temporal`
> the ratio is **0.18**, too small to reliably reorder.
>
> This means Findings 2, 3 and 5 below — including the Hybrid+Temporal /
> BM25+Temporal / TemporalOnly convergence noted in §3 — are **weighting
> artifacts as much as measurements**. "Hybrid+Temporal" is closer to
> "TemporalOnly with a hybrid tiebreak" than to a balanced fusion. This is
> independent of the qrels question and would hold under any ground truth.
> Note that the α=1.0 configuration defect above compounds this: the "hybrid"
> base is also pure BM25, so the tiebreaker is not even a hybrid.
>
> Reported, not fixed: correcting it means re-deriving per-base constants and
> re-running the β grid search, which will change the headline temporal numbers.

> **📋 DENSE RETRIEVER VERIFIED SOUND — the low Dense score is an evaluation
> artifact, not a defect.** Dense Recall@10 (0.070) is far below BM25 (0.275),
> which could indicate a broken retriever. It is not.
> `evaluation/sanity_dense.py` inspects raw output for a query with known
> references. Dense returns cosine scores in a healthy band (0.729–0.792 for
> L2-normalised embeddings, monotonically sorted), retrieves topically correct
> results (stray-property and reward-for-return notices for a
> "strayed horse reward advertisement" query), and finds 3 of 5 relevant
> documents at ranks 5, 6 and 12.
>
> The low aggregate score is explained by the ground truth, not the retriever:
> term-overlap qrels select lexically similar documents, which favours BM25 and
> disadvantages a semantic retriever. This is an additional instance of the
> lexical-bias confound, and it is a further reason the BM25-over-Dense ordering
> should be read as unconfirmed rather than as a retriever comparison.

**Date**: 2026-09-28 (v3; supersedes v2 of 2026-09-15)  
**Corpora**:  
- Small: 1800–1810, **ethsearch_chunks_small** (3,543 chunks), **qrels_small.json** (19 validated queries)  
- Expanded: 1800–1869, **ethsearch_chunks** (49,933 dated documents / 50,000 chunks), **qrels_expanded.json** (87 scored queries of 107 entries)

**Evaluation**: Dual-path (metrics + bootstrap_significance.py, 10,000 resamples, 95% CI)  
**RRF Parameters**: Small corpus: k=10, α=0.7 (from dedicated sweep); Expanded corpus: k=10, α=1.0 (**pure BM25 — see configuration defect above**)  
**Temporal β**: Small: β=0.3 (grid search); Expanded: β=0.5 (extended grid search)

---

## Summary Table: Recall@10 and MRR (95% Bootstrap CI)

| Ranker | Small Corpus (1800–1810) | Expanded Corpus (1800–1869) | Δ (Ex−Sm) R@10 | Δ (Ex−Sm) MRR |
|--------|--------------------------|----------------------------|----------------|---------------|
|        | R@10 [CI] | MRR [CI] | R@10 [CI] | MRR [CI] | | |
| **BM25** | 0.295 [0.126, 0.474] | 0.329 [0.118, 0.539] | 0.275 [0.207, 0.348] | 0.318 [0.238, 0.404] | **−0.020** | **−0.011** |
| **Dense** | 0.137 [0.021, 0.295] | 0.122 [0.009, 0.278] | 0.070 [0.039, 0.105] | 0.121 [0.063, 0.188] | **−0.067** | **−0.001** |
| **Hybrid** | 0.316 [0.158, 0.484] | 0.343 [0.147, 0.547] | 0.275 [0.205, 0.348] | 0.318 [0.238, 0.405] | **−0.041** | **−0.025** |
| **Hybrid+Temporal** | 0.389 [0.221, 0.568] | 0.401 [0.199, 0.611] | 0.373 [0.295, 0.450] | 0.491 [0.397, 0.582] | **−0.016** | **+0.090** |
| **Hybrid+Metadata** | 0.316 [0.147, 0.484] | 0.343 [0.141, 0.547] | 0.275 [0.207, 0.348] | 0.318 [0.237, 0.406] | **−0.041** | **−0.025** |
| **Final** | 0.389 [0.221, 0.568] | 0.375 [0.187, 0.573] | 0.343 [0.270, 0.420] | 0.457 [0.364, 0.553] | **−0.046** | **+0.082** |
| **BM25+Temporal** | 0.347 [0.168, 0.526] | 0.426 [0.216, 0.637] | 0.373 [0.298, 0.448] | 0.491 [0.397, 0.585] | **+0.026** | **+0.065** |
| **Dense+Temporal** | 0.137 [0.021, 0.295] | 0.122 [0.009, 0.279] | 0.105 [0.064, 0.150] | 0.143 [0.082, 0.211] | **−0.032** | **+0.021** |
| **TemporalOnly** | 0.347 [0.179, 0.537] | 0.426 [0.216, 0.637] | 0.373 [0.298, 0.452] | 0.491 [0.399, 0.586] | **+0.026** | **+0.065** |
| **MetadataOnly** | 0.295 [0.126, 0.474] | 0.329 [0.132, 0.539] | 0.275 [0.207, 0.348] | 0.318 [0.236, 0.403] | **−0.020** | **−0.011** |

All expanded-corpus figures regenerated on n=87 (`evaluation/ablation_matrix_results.json`).

---

## Sanity Check (Identical-3-Decimals Tell)

**PASS**: No ranker produces identical results to 3 decimal places across the two corpora. This confirms:
- Separate indices (`ethsearch_chunks_small` vs `ethsearch_chunks`) are correctly scoped
- Separate qrels (`qrels_small.json` 19 queries vs `qrels_expanded.json` 87 scored queries) are correctly used
- No accidental index/qrels reuse (the prior scoping bug tell)

> **Driver bug found and fixed while producing this version.**
> `evaluation/run_ablation_matrix.py` read `data/qrels.json` for the *small* arm.
> `data/qrels.json` is byte-identical to `data/qrels_expanded.json`, so the small
> arm was silently evaluated on the 90 expanded queries against the small index,
> yielding R@10=0.1022 / MRR=0.1411 instead of 0.295 / 0.329. The stored v2
> numbers match `qrels_small.json` (n=19) exactly, so the published figures were
> correct and the driver had drifted from the run that produced them. The driver
> now reads `qrels_small.json` and prints both query counts. Verified: the small
> arm reproduces 0.295 / 0.329.

**A note on the "Identical?" column.** This check only compares *across* corpora.
It cannot detect rankers that are identical *within* a corpus — which is exactly
what `Hybrid` (α=1.0) and the temporal trio are. Within-corpus degeneracy is
checked separately by `evaluation/check_ranker_distinctness.py`; see the
configuration defect section above.

| Ranker | Small R@10/MRR | Expanded R@10/MRR | Identical? |
|--------|----------------|-------------------|------------|
| BM25 | 0.295 / 0.329 | 0.275 / 0.318 | ❌ |
| Dense | 0.137 / 0.122 | 0.070 / 0.121 | ❌ |
| Hybrid | 0.316 / 0.343 | 0.275 / 0.318 | ❌ |
| Hybrid+Temporal | 0.389 / 0.401 | 0.373 / 0.491 | ❌ |
| Hybrid+Metadata | 0.316 / 0.343 | 0.275 / 0.318 | ❌ |
| Final | 0.389 / 0.375 | 0.343 / 0.457 | ❌ |
| BM25+Temporal | 0.347 / 0.426 | 0.373 / 0.491 | ❌ |
| Dense+Temporal | 0.137 / 0.122 | 0.105 / 0.143 | ❌ |
| TemporalOnly | 0.347 / 0.426 | 0.373 / 0.491 | ❌ |
| MetadataOnly | 0.295 / 0.329 | 0.275 / 0.318 | ❌ |

---

## Key Findings

### 1. **BM25 is near-invariant to corpus span** (Δ R@10 = −0.020)
Small: 0.295, Expanded: 0.275. Slight drop on the larger corpus; CIs overlap.

### 2. **Hybrid (RRF) outperforms BM25 on small corpus; is not a hybrid on expanded**
- Small: Hybrid R@10=0.316 vs BM25 0.295
- Expanded: Hybrid = BM25 (both 0.275) — **because α=1.0 makes Hybrid pure BM25**
  by configuration, verified behaviourally (identical top-50 on 88/88 queries).
  This is a configuration property, **not** evidence that fusion does not help.
- RRF sweep validated: small corpus benefits from α=0.7. On the expanded corpus
  the sweep selected α=1.0, i.e. it selected *no dense contribution*. The
  sweep never actually tested a genuine hybrid on this corpus.

### 3. **Temporal reranking is the dominant positive signal**
- **Hybrid+Temporal** > **Hybrid**: +0.073 R@10 (small), +0.098 R@10 (expanded)
- **TemporalOnly** achieves highest MRR on both corpora (0.426 / 0.491)
- **BM25+Temporal** > **BM25** on both corpora: +0.052 R@10 (small), +0.098 R@10 (expanded) — **FIXED** from prior bug (BM25 was on raw scale, now on RRF scale)
- **Dense+Temporal** slightly improves Dense (0.070 → 0.105, not significant)

**Convergence on expanded corpus — metrically, not behaviourally.** Hybrid+Temporal,
BM25+Temporal, and TemporalOnly all reach **R@10=0.373** and **MRR=0.491** on the
1800–1869 corpus. At β=0.5 the temporal z-score dominates the base signal, so the
base retriever acts only as a tiebreaker and the three reach identical scores.

> **Correction 2026-09-28.** An earlier draft of this report stated the three are
> "functionally equivalent". A behavioural check (identical ranked top-50 on every
> scored query, `evaluation/equivalence_classes.py`) shows this is only partly
> true: `BM25+Temporal` and `Hybrid+Temporal` return **byte-identical top-50 on
> 88/88 queries**, but **`TemporalOnly` is a distinct system** with a different
> top-50 on most queries. The three are **metrically indistinguishable**
> (Δ = 0.0000) without being **behaviourally identical**. The convergence is a
> real property of the scores; the claim of functional identity was not, and has
> been withdrawn. See the equivalence-class table.

**Two compounding causes, both configuration-level, not measured effects:**

1. **α=1.0 removes the hybrid.** The base under the "Hybrid" label is pure BM25
   (see the configuration defect section). So "Hybrid+Temporal" is
   "BM25+Temporal", which is why those two are byte-identical in output
   (88/88 queries).
2. **β=0.5 z-score dominance removes the base's influence.** Documented
   independently in `AUDIT_RAW_SCORE_MERGE.md`: the temporal adjustment's
   dynamic range exceeds the RRF base's (ratio 1.34), so the base acts as a
   tiebreaker. Hybrid+Temporal matches TemporalOnly in the **top-10 on 74/88
   queries**, differing only in tail documents that do not affect top-10
   metrics.

**Therefore this finding supports: temporal re-ranking of a BM25 candidate list
helps substantially on this corpus.** It does **not** support a claim about
hybrid-plus-temporal fusion, because on this corpus the hybrid component is
absent twice over — once by α=1.0, and again by β=0.5 dominance.

#### Reconciling the +0.17 MRR gain with "ties BM25"

Two apparently conflicting figures appear in this report. They are both correct
and they measure different things.

| Figure | Source config | Base | Base MRR | +Temporal MRR | Gain |
|---|---|---|---|---|---|
| **+0.173** | ablation matrix, α_rrf=1.0 | **pure BM25** | 0.318 | 0.491 | +0.173 |
| **+0.056** (p=0.20) | β sweep, α_rrf=0.5 | genuine hybrid | 0.197 | 0.375 | +0.178 vs *its own* base, +0.056 vs BM25 |

The +0.173 is temporal applied to a **strong BM25 candidate pool**. The +0.056
is temporal applied to a **genuine hybrid pool damaged by dense retrieval**
(which drags Hybrid down to 0.197, *below* BM25's 0.318). Temporal recovers
most of that damage, which is a larger *repair* but a smaller *level* — so
"temporal ties BM25" and "temporal gains +0.17 MRR" are not in conflict. The
best system is 0.491, reached only from the BM25 pool.

**But the +0.173 is not a result about combining content and time.** In that same
α=1.0 configuration, **`TemporalOnly` also scores exactly 0.491** — and
`TemporalOnly` is **content-blind**: it takes the BM25 candidate pool and sorts
it purely by temporal score, ignoring the query's content terms entirely.

> A ranker that never looks at what the query is *about* — that only looks at
> *when* documents were published — **exactly matches the best combined ranker**.
> The +0.173 MRR gain is therefore attributable to **date alignment between
> queries and their qrels**, not to any fusion of lexical/semantic relevance with
> temporal reasoning. There is no evidence here that the system is answering
> "what is this about *and* when."

This report's own §Findings 6 spot-check already showed the mechanism directly:
across five queries, `TemporalOnly`'s top-1 result was topically wrong for four
("War of 1812 navy battles" → an 1812 oak-timber sale; "Treaty of Ghent 1814" →
an 1814 Kentucky land dispute). The qrels are decade-aligned with their queries
by construction, because they were built by term-overlap matching on queries
that name the decade. A date-sorter is therefore well-matched to the
evaluation, and the gain cannot be separated from that alignment using this
instrument.

**Practical statement of the finding:** temporal re-ranking raises scores on this
qrels set by a large, robust margin, and it does so to the same degree as a
content-blind date sort. Whether that margin reflects genuine temporal relevance
or ground-truth date alignment is **not determinable** from term-overlap qrels.

### 4. **Metadata contributes nothing**
- Hybrid+Metadata = Hybrid (diff=0.000)
- Final vs Hybrid+Temporal: Final adds metadata, drops R@10 by 0.030 (expanded)
- MetadataOnly = BM25 (identical scores) — scorer defaults to neutral (0.5) for most queries

### 5. **Corpus-span sensitivity (no direction flips)** — 10-year vs **70-year**
| Ranker | Small R@10 | Expanded R@10 | Δ | Pattern |
|--------|------------|---------------|---|---------|
| Hybrid | 0.316 | 0.275 | −0.041 | Same ranker as BM25 on expanded (α=1.0) |
| Hybrid+Temporal | 0.389 | 0.373 | −0.016 | Temporal helps both, slightly more on small |
| Hybrid+Metadata | 0.316 | 0.275 | −0.041 | Same as Hybrid |
| Final | 0.389 | 0.343 | −0.046 | Same pattern |
| TemporalOnly | 0.347 | 0.373 | +0.026 | Only ranker improving on expanded |
| BM25+Temporal | 0.347 | 0.373 | +0.026 | Improves on expanded (unlike BM25 alone) |

**No ranker flips direction.** Note this contrast is now 10-year vs **70-year**,
not 10-year vs 100-year. The prior 10-vs-100 framing overstated the span by 30
years; see the corpus correction at the top of this report.

### 6. **TemporalOnly spot-check confirms date-matching not topical relevance**
| Query | Top-1 Result | Topical? |
|-------|--------------|----------|
| "War of 1812 navy battles" | train_7085 (1812) — oak timber sale | ❌ No |
| "Treaty of Ghent 1814" | train_6790 (1814) — Kentucky land dispute | ❌ No |
| "Jackson Bank War 1832" | train_37123 (1832) — coffee advertisement | ❌ No |
| "obituaries deaths 1806" | train_132 (1806) — legal notice | ✅ Partial |
| "real estate land for sale 1807" | train_1685 (1807) — account settlement | ❌ No |

TemporalOnly exploits qrels decade alignment, not semantic relevance.

---

## Significance — Equivalence Classes, with Clustered Sensitivity

> ### ⚠️ TWO METHOD CORRECTIONS 2026-09-28
>
> **(1) The previous CI-overlap test was the wrong test.** These sections
> previously reported significance via 95% CI overlap between two independently
> bootstrapped means, concluding almost nothing survives. That is invalid for a
> paired design: every ranker is scored on **the same query set**, so the
> contrast is inherently paired, and CI overlap discards that within-query
> correlation. Replaced with a **paired bootstrap on per-query metric
> differences** (50,000 resamples, shared resample matrix, two-sided, +1
> correction).
>
> **(2) Testing 45 ranker pairs tests duplicate behaviour.** Several of the 10
> rankers are not distinct systems at all. Grouping them into **behavioural
> equivalence classes** — identical ranked top-50 for every scored query *and*
> identical per-query metrics (`evaluation/equivalence_classes.py`) — collapses
> the family from 45 ranker pairs to a much smaller number of genuinely distinct
> comparisons. Bonferroni is applied over **C(k,2) class-pair contrasts**, not
> over 45 label-level pairs. This is the same correction in both directions: the
> old test was too conservative, and the old family was padded with tests of
> identical behaviour.
>
> **No ranker, corpus, index, or metric was modified.** Classes are established
> by re-running the existing rankers and comparing their actual output;
> statistics reuse the stored per-query metrics from
> `ablation_matrix_results.json`.
>
> **Every class-level contrast additionally carries two robustness checks:**
> a **cluster bootstrap** (resample *query decades* with replacement, relaxing
> independence across queries in the same decade) and a **paired sign test**
> (distribution-free, uses only the per-query sign of the difference). Each
> effect is reported with a 95% CI rather than a bare p-value.

### Equivalence classes

Established behaviourally, not from score coincidence. Two rankers share a class
only if they return the **identical top-50 document list on all 107 scored
queries** and have identical per-query Recall@10/MRR vectors.

**Expanded corpus (n=87) — 6 classes from 10 rankers:**

| Class | Members | Representative | Why they are one system |
|---|---|---|---|
| **C0** | `BM25`, `Hybrid`, `Hybrid+Metadata`, `MetadataOnly` | `BM25` | `α=1.0` makes Hybrid pure BM25; the metadata term is inert; `MetadataOnly` falls back to the BM25 candidate order. **All four return byte-identical top-50 lists on 88/88 queries.** |
| **C1** | `Dense` | `Dense` | — |
| **C2** | `BM25+Temporal`, `Hybrid+Temporal` | `Hybrid+Temporal` | At β=0.5 the temporal z-score dominates the blend, so the base retriever is only a tiebreaker. Identical top-50 on 88/88. |
| **C3** | `Final` | `Final` | **Same architecture as C2 at a different blend weight** (`w_temp`=0.2 vs C2's `β`=0.5). Proven below: set `Final`'s weights to C2's and it collapses into C2 exactly. |
| **C4** | `Dense+Temporal` | `Dense+Temporal` | — |
| **C5** | `TemporalOnly` | `TemporalOnly` | **Behaviourally distinct from C2**, though metrically tied to it. |

#### Why `Final` (C3) is separate from C2 — controlled experiment

`Final` and C2 blend the same signals with different weights:

| System | Blend | Temporal share of blend |
|---|---|---|
| C2 (`Hybrid+Temporal`) | `0.7·hybrid + 0.5·temporal` | 0.5 / 1.2 = **41.7%** |
| `Final` as configured | `0.7·hybrid + 0.2·temporal + 0.1·meta` | 0.2 / 1.0 = **20.0%** |

The first draft of this section attributed the difference to `Final`'s non-zero
metadata weight. **That was wrong.** Re-running `Final` against the same 88
queries (`evaluation/final_vs_c2_diagnostic.py`):

| Variant | Weights | Identical top-50 to C2 | Identical top-10 to C2 |
|---|---|---|---|
| `Final` as configured | (0.7, 0.2, 0.1) | 18/88 | 32/88 |
| **metadata weight 0, rest renormalized** | (0.7778, 0.2222, 0) | **18/88** | **32/88** |
| **control — weights matched to C2** | (0.7, 0.5, 0.0) | **88/88** | **88/88** |

**Zeroing the metadata weight changes nothing at all** — the output is identical
to the configured `Final` on every query. When `Final`'s weights are set to C2's
exactly, it becomes **byte-identical to C2 on all 88 queries**.

**The cause is the blend weights, not the metadata term.** C3 is not a different
architecture; it is the *same* architecture operating at a lower temporal weight.
The equivalence classes are therefore partly a **weight-sensitivity map**, not
only an architecture map: C0 (no temporal), C3 (temporal 20%), C2 (temporal
42%), C5 (temporal only) are four operating points of one design.

#### Is the metadata term really inert? Yes — and the reason is sharper than stated

Checked per query across each query's full 50-document candidate pool
(`evaluation/final_vs_c2_diagnostic.py`):

| | Queries |
|---|---|
| Metadata score **constant** within the pool | **88/88** |
| Metadata score **varying** within the pool | **0/88** |

Two different mechanisms produce that constancy, and both are worth stating:

- **82 queries** extract no `periods` from the parser, so every document falls
  to the neutral default `m_score = 0.5`.
- **6 queries** (`q17`–`q20` era-named, plus `q71` "Civil War Fort Sumter" and
  `q76` "Reconstruction acts Congress") *do* extract `periods`
  (`Jeffersonian Era`, `Early Republic`, `American Civil War`,
  `Reconstruction Era`), so a discriminating metadata score **was** computed —
  but **`historical_period` is unpopulated on every document in the index**
  (0/50 documents carry the field, 0 matches, for every one of these queries).
  The substring match can never fire, so all documents score `0.0`.

**Reconciliation.** "Metadata is inert" is correct as stated, but the previous
framing implied it was inert *by design* (a neutral constant). The evidence is
sharper: the term is inert **because the field it reads is empty in the index**,
which is a data gap, not a design choice. If `historical_period` were populated,
those 6 era queries would get a non-constant metadata signal and `Final` could
genuinely diverge for that reason. This does not affect any conclusion here — it
means the metadata channel has **never actually been tested**, and the `Final`
configuration's distinguishing feature is untested rather than proven useless.

**Small corpus (n=19) — 8 classes from 10 rankers:**
`C0={BM25, MetadataOnly}`, `C1={Dense}`, `C2={Hybrid, Hybrid+Metadata}`,
`C3={Hybrid+Temporal}`, `C4={Final}`, `C5={BM25+Temporal}`, `C6={Dense+Temporal}`,
`C7={TemporalOnly}`. Only `MetadataOnly≡BM25` and `Hybrid≡Hybrid+Metadata` collapse;
the temporal rankers are **all** behaviourally distinct here, so the small corpus
keeps 8 classes and 28 contrasts.

> **This corrects an earlier claim in this report.** The previous revision
> asserted that `Hybrid+Temporal`, `BM25+Temporal` and `TemporalOnly` all
> "converge" to identical behaviour. That holds on the **small** corpus and on
> their *metrics* on the expanded corpus, but **not behaviourally on the expanded
> corpus**: `BM25+Temporal≡Hybrid+Temporal` (C2) while `TemporalOnly` is its own
> class (C5) with a different top-50 on most queries. They are metrically
> indistinguishable (Δ = 0.0000) without being the same function.

---

## Class-Level Contrasts with Clustered Sensitivity

Bonferroni α = 0.05 / C(k,2): **expanded α = 0.05/15 = 0.003333**;
**small α = 0.05/28 = 0.001786**.
`q` = paired query bootstrap, `c` = decade-cluster bootstrap, `s` = sign test.
CIs are 95% and oriented so the sign matches the stated winner.

### Expanded corpus (n=87) — the two headline contrasts, all three tests agreeing

| Contrast | Δ R@10 | 95% CI (query) | 95% CI (cluster) | p_q | p_c | p_s |
|---|---|---|---|---|---|---|
| **{BM25+Temporal, Hybrid+Temporal} > {BM25, Hybrid, Hybrid+Metadata, MetadataOnly}** | **+0.0989** | [+0.060, +0.143] | **[+0.069, +0.138]** | 0.00004 | 0.00004 | 0.0000 |
| **`TemporalOnly` > {BM25-family}** | **+0.0989** | [+0.060, +0.143] | **[+0.069, +0.138]** | 0.00004 | 0.00004 | 0.0000 |
| `Final` > {BM25-family} | +0.0690 | [+0.039, +0.103] | [+0.051, +0.088] | 0.00004 | 0.00004 | 0.0000 |
| `BM25` > `Dense` | +0.2046 | [+0.138, +0.274] | [+0.097, +0.293] | 0.00004 | 0.00004 | 0.0000 |
| `BM25` > `Dense+Temporal` | +0.1701 | [+0.106, +0.237] | [+0.058, +0.271] | 0.00004 | 0.00024 | 0.0000 |
| {temporal} > `Dense` | +0.3034 | [+0.232, +0.379] | [+0.219, +0.370] | 0.00004 | 0.00004 | 0.0000 |
| `Final` > `Dense` | +0.2736 | [+0.205, +0.345] | [+0.173, +0.350] | 0.00004 | 0.00004 | 0.0000 |
| {temporal} > `Dense+Temporal` | +0.2690 | [+0.198, +0.343] | [+0.176, +0.347] | 0.00004 | 0.00004 | 0.0000 |
| `Final` > `Dense+Temporal` | +0.2391 | [+0.172, +0.310] | [+0.136, +0.325] | 0.00004 | 0.00004 | 0.0000 |
| `Dense+Temporal` > `Dense` ⚠ | +0.0345 | [+0.012, +0.064] | [+0.014, +0.061] | 0.00024 | 0.00012 | **0.0039** |
| {temporal} > `Final` ⚠ | +0.0299 | [+0.009, +0.055] | [+0.008, +0.062] | 0.00044 | 0.00100 | **0.0078** |

**Counts: 14 of 15 class contrasts survive under `q`, 14 under `c`, 11 under `s`.**
Not significant at class level: {temporal} vs `Final` (metrically tied, Δ=0.0000),
and the three flagged rows below. **Unchanged from n=88** — removing the broken
q57 moved no contrast across a threshold.

> **The "12 of 12" claim is withdrawn and replaced.** The previous revision
> reported "all three temporal rankers beat all four non-temporal rankers — 12
> of 12 — at an identical +0.0977". That uniformity was an **artifact of
> duplicate labels**, not a finding: the four "non-temporal" rankers are a
> *single* behaviour (C0), and two of the three "temporal" rankers are a
> *single* behaviour (C2). The 3×4 grid is really **two** independent class-level
> contrasts — C2 > C0 and C5 > C0 — both +0.0977, both confirmed by the cluster
> bootstrap and the sign test. The uniformity is now explained rather than
> presented as corroboration, and the multiple-comparison burden drops from 45
> to 15.

### Flagged: contrasts whose conclusion changes under a robustness check

Three expanded Recall@10 contrasts and three expanded MRR contrasts do **not**
survive all three tests. They are reported as **not established**.

| Contrast | Metric | Effect | 95% CI (cluster) | Survives | Fails | Reading |
|---|---|---|---|---|---|---|
| `Dense+Temporal` > `Dense` | R@10 | +0.0341 | [+0.014, +0.061] | q, c | **s** (0.0039) | Effect is real in the mean but rests on too few winning queries to clear an exact sign test. Marginal. |
| {temporal} > `Final` | R@10 | +0.0295 | [+0.008, +0.061] | q, c | **s** (0.0078) | Same pattern. Treat `Final` and the temporal classes as **tied**. |
| `BM25` > `Dense` | MRR | +0.1969 | [+0.054, +0.333] | q, s | **c** (0.00452) | Cluster bootstrap inflates p from 0.00004 to 0.00452, just above α. Threshold-boundary. |
| `BM25` > `Dense+Temporal` | MRR | +0.1757 | [+0.031, +0.311] | q, s | **c** (0.01412) | Same pattern, larger miss. |

**What the failures mean.** The sign test is *more conservative* than the
mean-based tests: it discards magnitude and asks only how many queries each
system wins. The two small effects (+0.034, +0.030) are carried by few queries
and fail it. The cluster bootstrap is *less* confident than the query bootstrap
on the two BM25-vs-Dense MRR contrasts, because Dense's deficit is not uniform
across decades once MRR — which is sensitive to *rank* — is used. **Neither
check disturbs the headline temporal effect**, whose cluster CI
[+0.067, +0.138] excludes zero and whose sign test returns p ≈ 0.

### What the 8 clusters actually are

The corpus spans **7 decades (1800–1869)**, so 7 decade buckets are expected.
The 8th cluster, `no_year`, is a catch-all, not a decade
(`evaluation/cluster_breakdown.py`):

**Rule.** Take every 4-digit year in 1800–1869 found in the query text, take the
**median**, floor it to a decade. If the text contains no such year, assign
`no_year`.

| Cluster | n | Parser resolves temporal intent | Query types | refs/query |
|---|---|---|---|---|
| 1800s | 11 | 10/11 | before_after 3, explicit_year 4, range 4 | 5.00 |
| 1810s | 9 | 9/9 | before_after 1, explicit_year 7, range 1 | 4.56 |
| 1820s | 9 | 9/9 | explicit_year 7, range 2 | 5.00 |
| 1830s | 10 | 10/10 | explicit_year 10 | 5.00 |
| 1840s | 9 | 9/9 | explicit_year 8, range 1 | 4.56 |
| 1850s | 9 | 9/9 | explicit_year 8, range 1 | 5.00 |
| 1860s | 11 | 11/11 | explicit_year 11 | 5.00 |
| **no_year** | **20** | **4/20** | none 16, **period 4** | 5.00 |

> **Corrected in v3.2.** "Parser resolves temporal intent" is now
> `is_constrained` (window resolved **and** covering <95% of the 1800–1869
> span), not merely "a window was produced". The 1800s cell drops from 11/11 to
> 10/11 because `q15` (*"medicines apothecary bitters since 1802"*) resolves to
> 1803–1869 = **67 of 70 years (95.7%)** and therefore cannot separate
> candidates. The `no_year` type mix changes from *none 14, period 6* to
> *none 16, period 4* because `q25` and `q57` were relabelled (see below).
> Overall split: **71 constrained / 17 unconstrained** (was 72/16).

**`no_year` is heterogeneous and should not be read as "non-temporal".** It
mixes 16 genuinely non-temporal queries with 4 era-named ones (`q17`–`q20`) whose
temporal intent the parser resolves from a period table rather than from a
literal year. Only 4 of its 20 queries carry a resolved, discriminating intent.
"Text has no literal year" is therefore **not** the same as "no temporal
intent", and the cluster boundary is a property of the text, not of the intent.

### Per-cluster effects — C2 > C0 and C5 > C0

Paired Recall@10 difference (winner − loser), by cluster:

| Cluster | n | C2 > C0 | C5 > C0 | C3 (Final) > C0 | BM25 > Dense |
|---|---|---|---|---|---|
| 1800s | 11 | +0.0909 | +0.0909 | +0.0909 | +0.2364 |
| 1810s | 9 | +0.1111 | +0.1111 | +0.1111 | +0.1333 |
| 1820s | 9 | **+0.2000** | **+0.2000** | +0.0667 | **+0.0000** |
| 1830s | 10 | +0.0600 | +0.0600 | +0.0600 | +0.2200 |
| 1840s | 9 | +0.0889 | +0.0889 | +0.0667 | **+0.0000** |
| 1850s | 9 | +0.1556 | +0.1556 | +0.0889 | +0.1556 |
| 1860s | 11 | +0.1091 | +0.1091 | +0.0727 | +0.2727 |
| no_year | 19 | **+0.0421** | **+0.0421** | +0.0316 | **+0.3895** |
| **all** | **87** | **+0.0989** | **+0.0989** | +0.0690 | +0.2046 |

> **n=87:** every per-decade figure is **identical** to n=88. Only the `no_year`
> aggregate moves (+0.0400 → +0.0421) and the all-queries mean
> (+0.0977 → +0.0989), because the removed q57 was a `no_year` member whose
> Δ was exactly 0.

The temporal effect is **positive in every cluster**, but it is roughly 2–4×
weaker in `no_year` (+0.0400) than in the year-bearing decades. That is the
expected shape for a date-driven effect and is consistent across all seven
decades, so it is not a single-decade artifact.

#### Resolved: `TemporalOnly` on a query with no extracted constraint is a true no-op

The `no_year` cell raises an obvious objection. `TemporalOnly` (C5) is
content-blind — it never reads the query text — so a query the parser leaves
unconstrained ought to leave it nothing to sort on, and it ought to collapse
onto the BM25 ordering. A *positive* +0.0400 there implies either a hidden
default range or a hidden tie-break. **There is neither**
(`evaluation/trace_temporal_only_noop.py` → `temporal_only_noop_trace.json`).

The code path, `evaluation/ablation_rankers.py:198`:

```python
def rank_temporal_only(query, size=10, index_name=DEFAULT_INDEX):
    temporal_intent = parser.parse(query)
    query_start = temporal_intent.get('start_year')
    query_end   = temporal_intent.get('end_year')
    candidates  = search_bm25(query, size=SHARED_FETCH_SIZE, ...)   # score-descending
    if query_start is None or query_end is None:
        for r in candidates:
            r['final_score'] = 0.0
        return candidates[:size]          # no sort, no date term, no default range
    ...
```

`TemporalParser.parse` (`temporal/temporal_parser.py:38-52`) leaves
`start_year`/`end_year` as `None` unless a literal year, a range, a
before/after operator, or a gazetteer period matched. There is **no else-branch,
no corpus-bounds default, and no neutral midpoint**. The no-constraint branch
writes `final_score = 0.0` on every candidate and returns the list *unsliced
into a sort* — a true no-op, because `search_bm25` already returns hits in
descending score order.

Tested behaviourally rather than by inspection, over all 87 scored queries:

| Subset | n | TemporalOnly output identical to BM25, rank-for-rank |
|---|---|---|
| parser-unconstrained | 16 | **16/16** (max \|Δ Recall\| = 0.0000000000) |
| parser-constrained | 72 | 3/72 (the other 69 are genuinely date-sorted) |

So the +0.0400 is **not** produced by the unconstrained queries. Decomposing the
cluster:

| Subset of `no_year` | n | mean Δ Recall@10 (C5 − C0) |
|---|---|---|
| all | 20 | **+0.0400** |
| parser-**un**constrained | 16 | **+0.0000** |
| parser-**con**strained | 4 | **+0.2000** |

**The entire `no_year` effect comes from the 4 queries the parser *did* resolve**
— the era-named ones, which get a gazetteer window with no literal year in the
text. Within those 4, only one query moves at all: `q20` (*"letters editor
public opinion Early National Period"*, resolved 1789–1824) gains **+0.8**; `q17`,
`q18` and `q19` are exact ties. A 20-query mean of +0.0400 is therefore **one
query's gain divided by twenty** — the cluster's "2–4× weaker temporal effect"
is not a weakened effect at all, it is a single query. The correct reading is
that `no_year` contains **no evidence** about the temporal effect, in either
direction, and should not be cited as a small positive.

#### The sentinel-bound bug and `is_constrained` (fixed in v3.2)

`temporal_parser.py` used to resolve `before Y` → `(0, Y−1)` and `after Y` →
`(Y+1, 2026)`. Both sentinels lie far outside the indexed data, and the resulting
windows **read as if they exclude nothing** when against a 1800–1869 corpus they
exclude six of seven decades. `before 1808` is not an open-ended constraint; it
means 1800–1807.

Two changes, both in `temporal/temporal_parser.py`:

1. **Sentinels clamped to the real corpus bounds**, read from
   `configs/config.yaml` (`corpus_start_year: 1800`, `corpus_end_year: 1870`
   exclusive → 1869 inclusive) rather than hardcoded. `before 1808` now yields
   `(1800, 1807)`; `after 1805` yields `(1806, 1869)`.
2. **New `is_constrained` flag**, False when a window was resolved but covers
   **≥95% of the corpus span**. This separates *"did we get a window"* from
   *"does the window discriminate"* — a resolved window that swallows the corpus
   is constant across every candidate, so scoring it as a constraint pays a
   z-scored temporal adjustment for a term that carries no signal.
   `parse()` also returns `corpus_coverage` for auditability.

**What the rule actually catches — one query, not two.** An earlier note in this
report claimed the rule would catch `q13` and `q16` as "effectively
unconstrained". **That was wrong**, and it conflated the small corpus
(1800–1810) with the expanded one (1800–1869). Measured against the actual
70-year span:

| Query | Raw window | ∩ corpus | Coverage | Discriminating? |
|---|---|---|---|---|
| `q13` before 1808 | (0, 1807) | 1800–1807 | 8/70 = **11.4%** | **yes — strongly** |
| `q16` before 1810 | (0, 1809) | 1800–1809 | 10/70 = **14.3%** | **yes — strongly** |
| `q14` after 1805 | (1806, 2026) | 1806–1869 | 64/70 = 91.4% | yes |
| `q15` since 1802 | (1803, 2026) | 1803–1869 | 67/70 = **95.7%** | **no — the only one** |

`q13` and `q16` are among the *most* discriminating queries in the set; they
select 8 and 10 of 70 years. Only `q15` trips the rule. Its window covers 96% of
the corpus, so the temporal term is near-constant over the candidate pool —
though empirically its `TemporalOnly` output is still **identical to BM25**
(17/17 unconstrained queries now reproduce BM25 exactly, max |Δ Recall| =
0.0000000000), because the residual ordering signal the sort does retain happens
to match BM25's. The rankers still branch on `start_year`/`end_year` being
non-`None` and have **not** been switched to `is_constrained`; that is a ranker
change and is out of scope here. The flag is currently diagnostic.

**Effect on every number in this report: none.** The per-cluster effects, the
per-query win/loss/tie table, the 14 class-level survivors, the 3 flagged
disagreements, the equivalence classes (6 expanded / 8 small) and the whole
K-sweep are all **byte-identical before and after**, because the 88 stored
per-query metrics are unchanged — clamping the sentinels alters only *which
queries are classified as constrained*, not what any ranker returned. The only
table that moves is the constraint-count column above, 72/16 → **71/17**.

#### Reconciled: gazetteer vs `temporal_type` labels (v3.2)

Two queries were labelled `temporal_type: "period"` but named eras absent from
`temporal/period_gazetteer.json`, so they extracted no window and silently fell
into the no-op branch: `q25` (*"Era of Good Feelings Monroe presidency"*) and
`q57` (*"Manifest Destiny Polk administration"*). All 6 period-labelled queries
were cross-checked (`evaluation/reconcile_period_labels.py` →
`period_label_reconciliation.json`); 4 resolve, 2 fell through.

The obvious fix — add the two missing eras to the gazetteer — turns out to be the
**wrong** one, and the evidence is unambiguous:

| Query | Named period (true span) | Reference doc years | Inside period? | If era were added |
|---|---|---|---|---|
| `q25` | Era of Good Feelings 1817–1825 | 1823 ×3, **1842 ×2** | 3/5 | R@10 1.000 → **0.600** |
| `q57` | Manifest Destiny / Polk 1843–1853 | 1829, 1831, 1833, 1838, 1839 | **0/5** | R@10 0.200 → **0.000** |

**`q57`'s references are not one year inside its named period.** The documents
the qrels calls relevant are from 1829–1839; Manifest Destiny begins in 1843.
Adding the era would make the temporal ranker sort *away* from every document
the query is supposed to retrieve, dropping its Recall@10 from 0.200 to 0.000.
The gazetteer is not incomplete in a way that matters here — **the label is
wrong, not the gazetteer.**

**Both queries were relabelled `period` → `none`** in `data/qrels.json` and
`data/qrels_expanded.json` (still byte-identical to each other). `temporal_type`
is metadata consumed only by analysis and annotation-pool code, never by
retrieval, so the relabel changes no result. It makes the label describe what
the system actually does, per the rule that labels record runtime behaviour
rather than author intent. Final label counts across the 107 entries:
**explicit_year 75, none 16, range 9, before_after 4, period 4.**

**A caveat this exposes.** q57 and q25 were not merely mislabelled — their
reference sets did not match their own query text. q57 is the clearer case: the
query asks about Manifest Destiny and the qrels pointed at 1829–1839 documents
that predate the idea by 4–14 years, matched on the token "administration".
**q57 has been removed from the expanded evaluation** (see caveat 14); **q25 is
retained** at 3/5 inside its era with this caveat attached, since a partial match
is not the same contradiction. Both queries are legitimate and should be
re-adjudicated in the human-qrels round.

**Three windows still leave the corpus**, which is a distinct and milder
mis-specification from the sentinel bug: `q18`/`q20` resolve to 1789–1824 via
the Early Republic gazetteer entry, and `q76` to 1865–1877 via Reconstruction.
Each still discriminates (35.7% and 7.1% coverage), so the flag correctly keeps
them constrained, but they sort a 1800–1869 corpus by a window it only partly
satisfies. The gazetteer entries themselves are the cause and are left
unchanged — the report's era coverage was not a stated scope for this fix.

**Note `BM25 > Dense` is exactly +0.0000 in the 1820s and 1840s.** The Dense
deficit is concentrated in the `no_year` cluster (+0.3800) — the one place with
no temporal confound to mask it. That is an internal consistency check in the
lexical-bias story: the reference is most lexically favourable to BM25 exactly
where the temporal confound is absent.

### Per-query breakdown of the 87 scored queries

Recall@10, from the winner's perspective:

| Contrast | Improved | Unchanged | Worse | Mean Δ |
|---|---|---|---|---|
| **C2 (temporal) > C0 (BM25-family)** | **23** | **64** | **0** | +0.0989 |
| **C5 (TemporalOnly) > C0** | **23** | **64** | **0** | +0.0989 |
| C3 (Final) > C0 | 19 | 68 | 0 | +0.0690 |
| C0 (BM25) > C1 (Dense) | 38 | 46 | 3 | +0.2046 |
| C2 (temporal) > C1 (Dense) | 49 | 38 | 0 | +0.3034 |
| C2 > C4 (Dense+Temporal) | 46 | 39 | 2 | +0.2690 |
| C4 (Dense+Temporal) > C1 (Dense) | 9 | 78 | 0 | +0.0345 |

**The temporal ranker never loses.** On 23 of 87 queries it improves, on 64 it is
an exact tie, and on **zero** queries is it worse. So the +0.0989 is not a broad
shift in ranking quality: it is a gain concentrated on roughly a quarter of the
query set. Per-query granularity is coarse — with ~5 references, Recall@10 moves
in steps of 0.2 — so the 23 wins carry a mean gain of ~0.37 each (about 1.9 extra
relevant documents surfaced).

This also explains the sign test's behaviour: it passed decisively (23 non-tied
wins, all positive, p ≈ 0) while failing the much smaller `Dense+Temporal` >
`Dense` effect (**9** wins out of 87). A 9/87 win count cannot clear an exact
binomial at α = 0.0033, and should not be expected to.

### Small corpus (n=19) — nothing survives a robustness check

2 of 28 class contrasts survive the query bootstrap on Recall@10
({temporal} > BM25 and `Final` > BM25, both +0.0947, p_q = 0.00052); **0 survive
the cluster bootstrap and 0 the sign test.** On MRR, 10 survive `q` and **0 survive
`c` or `s`.**

> **The small-corpus cluster bootstrap is degenerate and should not be read as
> evidence against the effect.** Its queries fall into only **3 clusters**
> (1800s: 11, 1810s: **1**, no_year: 7) because the corpus spans ten years.
> A cluster bootstrap needs enough clusters for a resampling distribution to
> mean anything; with 3, and one holding a single query, its attainable
> p-values are quantised and coarse (note how they cluster around 0.074 and
> 0.59 — these are artefacts of the cluster count, not measurements). The sign
> test is simply underpowered at n=19. **The honest reading of the small corpus
> is that it is too small and too temporally narrow to support any
> cluster-robust claim**, which is consistent with its long-standing treatment
> as underpowered rather than as contradicting the expanded corpus.

### Interpretation

**Established (expanded, n=87, robust to all three tests).** Two genuinely
distinct temporal behaviours — {BM25+Temporal, Hybrid+Temporal} and TemporalOnly —
each beat the single non-temporal behaviour {BM25, Hybrid, Hybrid+Metadata,
MetadataOnly} by **+0.0989 Recall@10** (cluster CI [+0.069, +0.138]), an effect
present in **every** query decade rather than concentrated in one. `Dense` and
`Dense+Temporal` are significantly worse than the BM25 family and the temporal
family, and `Final` sits between them (+0.0690 over BM25, tied with the temporal
classes).

**Still not established — and the class view sharpens the point.** `TemporalOnly`
is in the winning set. It **never inspects the query text**; it sorts the BM25
candidate pool purely by date. It beats real BM25 by the identical +0.0989 with
the identical confidence interval. A ranker that does not know what a query is
*about* matches, to four decimal places, the best content+time system. That is a
property of the **instrument** — the qrels are decade-aligned with their queries
by construction — not evidence of temporal reasoning.

**Clustering does not rescue validity, and should not be mistaken for doing so.**
The cluster bootstrap resamples *decades*, and the date-alignment confound acts
**within** every decade: each decade's queries are matched to that decade's
documents. So the effect is robust to *which decades* you sample and still fully
confounded. The cluster bootstrap is evidence the effect is not a single-decade
artefact; it is **not** evidence that the effect is about time rather than about
ground-truth date. The same applies to the sign test. **Robustness to
resampling is not validity against a biased instrument** — the two independent
confounds in this project (rank-5 truncation, qrels date alignment) are
properties of the reference, and no resampling scheme touches either.

**Where the Dense finding sits.** `Dense` remains the weakest class, but the
report no longer rests on it: 5 of the 14 class-level survivors do not involve
Dense, and the temporal findings are the ones that survive every check. The
Dense gap's own status is unchanged and still disputed — retriever verified
sound (`evaluation/sanity_dense.py`), 11% vs 37% reference reachability,
direction of the uncapped effect not determinable from a top-5-truncated
reference.

---

## Reference-Depth (K) Sensitivity

Every number in this report is conditioned on a hard **top-5 cut** of an
overlap-ranked candidate list. That cap is the "rank-5 truncation" confound, and
it is worth bounding rather than assuming away.

**Method** (`evaluation/qrels_depth_sensitivity.py`). The generator is
parameterized by reference depth K ∈ {5, 10, 20, 50}. Only the hard cap is
parameterized; the similarity threshold just above it (`max(1, top_overlap − 1)`)
is held fixed, and the candidate pool is computed **once** and sliced, so every
depth sees an identical pool and only the truncation point moves. Retrieval does
not depend on K, so each class's deduplicated top-10 is computed once and scored
against all four references — guaranteeing byte-identical system output across K.

**K=5 reproduces `data/qrels_expanded.json` exactly — asserted, not assumed.**
0/108 mismatches, with an identical reference-size distribution
(86 queries × 5 refs, 2 × 1, 20 × 0).

**The small corpus is excluded, and the exclusion is now understood.**
`data/qrels_small.json` cannot be reproduced at K=5 by any generator in the
repository (19/19 mismatches under the overlap generator, and still 19/19 after
restricting the pool to the small index's own 3,543 documents). A depth sweep
over an unreproducible reference would not be a controlled comparison, so it is
reported as excluded rather than approximated.

This was initially recorded as an unresolved provenance gap. It is not one — the
file is **hand-curated by design**, and the non-reproducibility is a property of
the instrument rather than a defect in it
(`evaluation/verify_small_qrels_provenance.py` → `small_qrels_provenance.json`):

1. **It is `data/qrels_original.json` minus `q18`, verbatim.** 19 of 20 queries,
   relevance sets byte-identical, `q18` dropped because its references fall in
   1810, outside the small window. `build_small_qrels.py` performs exactly this
   one subtraction.
2. **The single-doc seeds survive in the curated sets, 19/19.** The first
   committed `data/qrels.json` (`9350a5e`, `7c62c82`) assigned each query one
   `relevant_doc_id` — the top-1 BM25 hit, which `rebuild_qrels.py` prints for
   human verification. Every one of those 19 seed ids is still present in the
   final 5-id set, and sits at **position 1** for all four queries examined.
   The curated sets are seed-plus-expansion, which is the signature of a
   deliberate human pass, not a generated one.
3. **Two of the four named corrections are confirmed as text rewrites.** The last
   generator still carrying the pre-curation wording is `rebuild_qrels.py`'s
   `QUERIES` table. Against it: `q1` was proposed as `"lost pocket book reward"`
   and is now `"strayed horse reward advertisement"`; `q5` was proposed as
   `"obituaries deaths 1807"` and is now `"obituaries deaths 1806"`. `q4` and
   `q7` kept their proposed text, so those two were corrected on the *reference
   set* rather than the query text.
4. **The rewrites track the documents, which is what makes them evidence of
   curation rather than noise.** `q1`'s first reference `train_1707` reads
   *"Five dollars will be given for returning said horse, if strayed or if
   stolen"* — a strayed-horse reward, not a lost pocket book. `q5`'s five
   references are **all dated 1806** (a Gloucester County NJ death notice for
   Thomas Seede), so the query was corrected from 1807 to 1806 to match them.
   A generator following its own `selected_docs[4]['publication_year']`
   template — as `rewrite_qrels.py:37` does — would have emitted the correct year
   and needed no repair.
5. **The references are consecutive id runs and are corpus-specific.** They are
   `train_141`…`train_145`, `train_1569`…`train_1573` and so on: consecutive runs
   within a single source item, the shape of a human walking a document's chunks.
   All **86 distinct reference ids resolve in the small index and all fall inside
   1800–1810** (0 missing, 0 outside window).

**Consequence for the report.** The small-corpus arm (n=19) is a
**hand-adjudicated reference set**, which makes it a *different kind of
instrument* from the expanded arm's term-overlap set. That is a real asymmetry
and it cuts against the small corpus being read as a check on the expanded
result: the small corpus is arguably the better ground truth here and still
supports nothing (`evaluation/class_level_significance.py`: 2 of 28 class
contrasts survive the query bootstrap, **0 survive the cluster bootstrap or the
sign test**), while the expanded arm's 14 survivors rest on a noisier
automatically-generated reference. Two arms, two instrument qualities, and they
disagree — which is the strongest available argument that **neither** should carry
a claim without the human qrels round. The exclusion from the K-sweep stands;
its *reason* is now "not reproducible **because it is hand-made**", not
"provenance unknown".

### Results

| K | mean refs/query | C2 > C0 ΔRecall | C5 > C0 ΔRecall | BM25 > Dense ΔRecall | C2 wins/ties/losses |
|---|---|---|---|---|---|
| **5** (current) | 4.91 | **+0.0989** | **+0.0989** | **+0.2046** | 23 / 64 / 0 |
| 10 | 9.66 | +0.0964 | +0.0964 | +0.1300 | 34 / 54 / 0 |
| 20 | 17.97 | +0.0817 | +0.0817 | +0.1096 | 39 / 49 / 0 |
| 50 | 37.20 | +0.0643 | +0.0643 | +0.0866 | 47 / 41 / 0 |

**No conclusion changes at any K.** Every headline contrast survives the query
bootstrap, the decade-cluster bootstrap **and** the sign test at all four depths,
and the cluster CI excludes zero throughout (temporal at K=50: [+0.038, +0.097];
BM25 > Dense at K=50: [+0.053, +0.113]).

**The apparent shrinkage is a denominator effect, not a loss of signal.** Recall
divides by `len(references)`, which grows 7.6× from K=5 to K=50. Tracking the
*absolute* number of extra relevant documents surfaced in the top-10 removes the
denominator entirely, and it moves the opposite way:

| K | Temporal ΔRecall | Temporal **Δhits@10** | BM25>Dense ΔRecall | BM25>Dense **Δhits@10** |
|---|---|---|---|---|
| 5 | +0.0989 | **+0.494** | +0.2046 | **+0.977** |
| 10 | +0.0975 | +0.966 | +0.1304 | +1.184 |
| 20 | +0.0826 | +1.494 | +0.1091 | +1.701 |
| 50 | +0.0651 | **+2.115** | +0.0862 | **+2.207** |

The temporal advantage in raw retrieved documents **grows 4.3×** as the reference
deepens, and the number of queries it improves on rises from 23 to 47 of 87. So
K=5 *understates* the temporal effect in every sense except the recall ratio.
Anyone reading the declining recall column as "the effect decays with a better
reference" would be reading a denominator as a result.

**One contrast is genuinely more depth-sensitive than the other.** Relative to
K=5, the BM25-vs-Dense gap falls 58% (+0.2046 → +0.0862) while the temporal
effect falls 34% (+0.0989 → +0.0651). The Dense deficit is therefore about
**1.7× more sensitive to reference depth** than the temporal effect — consistent
with part of the Dense gap being reference/truncation-driven rather than a pure
retrieval failure. It remains large and significant at every K (and its absolute
hit gap *grows*, +0.977 → +2.250), so this is a caveat on its magnitude, not a
challenge to its existence.

### Why this bounds the truncation effect but does not fix it

Deeper references are **not** better ground truth here — they are measurably
worse (`evaluation/qrels_depth_noise.py`). The reference is built by term
overlap, so enlarging K admits progressively worse matches:

| K | mean refs/query | mean overlap | % of reference at overlap ≤ 1 | mean overlap of the docs admitted **beyond** K=5 |
|---|---|---|---|---|
| 5 | 4.91 | 2.176 | 25.2% | — |
| 10 | 9.66 | 2.047 | 30.2% | 1.914 |
| 20 | 17.97 | 1.899 | 36.2% | 1.795 |
| 50 | 37.20 | **1.766** | **41.2%** | **1.704** (43.7% at overlap ≤ 1) |

At K=50, 41% of the reference is admitted on a **single shared query term**, and
the tail beyond K=5 averages 1.70. The reference is getting *noisier*, not more
complete.

**Therefore:** the sweep shows the project's conclusions are **not an artifact of
the K=5 cut** — direction, significance, and absolute effect all hold under a
7.6× change in reference depth. But it **cannot convert the K=5 reference into
good ground truth**, because the alternative references are strictly worse
instruments. This bounds the truncation effect; it does not repair it. Repairing
it requires an independent relevance judgment (human qrels or a semantic
judgement), not a deeper slice of the same lexical overlap ranking. The
rank-5 truncation caveat must therefore remain in the paper.

*(Incidental: MRR rises monotonically with K for every ranker — 0.318 → 0.809 for
C2 — simply because a larger reference makes *some* relevant document more likely
to appear early. MRR levels are not comparable across K; only the paired
differences are.)*

**A caution about p-values at the floor.** Most surviving p-values are
0.00004, the resolution floor (2/50,001) of a 50,000-draw bootstrap — "no
resample went the wrong way". This is why every contrast is now reported with an
effect size and a 95% CI. The CIs are the interpretable quantity: they are wide
relative to the effect sizes (e.g. +0.0989 with a cluster CI spanning 0.069), so
the honest reading is *robustly separated but modest in magnitude*, not a
precise effect size.

**Reproduction.**
`evaluation/equivalence_classes.py` → `evaluation/equivalence_classes.json`
(class membership, verified behaviourally).
`evaluation/class_level_significance.py` →
`evaluation/class_level_significance.json` (all class contrasts with both
bootstraps, the sign test, and the flagged disagreements).
`evaluation/paired_bootstrap_significance.py` and
`evaluation/significance_seed_sensitivity.py` remain the label-level analysis and
its seed-stability check.

---

## Caveats

1. **Qrels lexical bias**: Term-overlap construction favours BM25; Dense disadvantaged
2. **Small corpus n=19, and it is a different kind of instrument**: it is **hand-curated** (seed-and-expand from human-verified top-1 BM25 hits, with two query texts corrected against the documents), not generated. Better ground truth than the expanded arm, yet it supports **nothing** (0 of 28 class contrasts survive the cluster bootstrap or sign test) while the noisier expanded arm yields 14 survivors. Bootstrap CIs are also very wide at n=19.
3. **Qrels temporal alignment**: 19 small-corpus queries all have explicit 1800-1809 temporal intent; TemporalOnly exploits this
4. **Metadata non-discriminative**: Period/location extraction is MVP; neutral default (0.5) masks signal
5. **Corpus span is 70 years, not 100**: the expanded corpus ends at 1869; 1870–1900 was never built. Root cause fixed, corpus not rebuilt
6. **Expanded "Hybrid" is pure BM25** (α=1.0), verified behaviourally; the RRF sweep selected no dense contribution
7. **Temporal rows are mis-calibrated** (β=0.5 z-score dominance, `AUDIT_RAW_SCORE_MERGE.md`), so "+Temporal" findings describe temporal re-ranking with a base tiebreaker
8. **Sanity check passed**: No ranker identical to 3 decimals across corpora → corpus scoping verified
9. **BM25+Temporal scaling fix**: Prior runs had BM25 on raw scale vs temporal on RRF scale; now both on RRF scale. Results updated.
10. **Near-duplicate documents**: The corpus contains sibling documents from the same source item (`train_3847`–`train_3850`, `train_4100`—`train_4102`). Qrels credit only listed IDs, so a retrieved sibling earns no credit. This depresses all methods and is not quantified.
11. **Sentinel year bounds (FIXED in v3.2)**: `before Y` used to resolve to `(0, Y−1)` and `after Y` to `(Y+1, 2026)`, both far outside the indexed data, making the windows *appear* unconstrained when they are not. Now clamped to the `configs/config.yaml` span, with a new `is_constrained` flag (False at ≥95% corpus coverage). One query trips the rule: `q15`. The rankers still branch on the raw window and have **not** been switched to the flag; that remains a ranker change and is out of scope.
12. **Gazetteer/labels (RECONCILED in v3.2)**: `q25` was labelled `temporal_type: "period"` but named an era absent from the gazetteer, so it parsed to no constraint. **Relabelled to `none`** rather than extending the gazetteer, because its reference documents do not sit in the named period (3/5 inside Era of Good Feelings 1817–1825; two references are from 1842) and adding the era would drop its Recall@10 from 1.000 to 0.600. The label described the query author's intent, not the system's behaviour.
13. **Three windows still leave the corpus**: `q18`/`q20` resolve to 1789–1824 (Early Republic) and `q76` to 1865–1877 (Reconstruction). All three still discriminate and are correctly counted constrained, but they sort a 1800–1869 corpus against a partially unsatisfiable window.
14. **Three broken queries removed (n=90 → n=87)**: `q89`, `q98` (references temporally impossible for their topics) and `q57` (references 4–14 years predating Manifest Destiny, matching on the token "administration"). `q57` is the only one whose query is *answerable* — the corpus does contain era-appropriate material — so it should be regenerated in the human-qrels round rather than treated as unsatisfiable. Its exclusion is a gap in the current reference set, not a property of the corpus.

---

## Recommendations (Reframed as Hypotheses for Future Work)

Given wide CIs on small corpus and qrels limitations, treat these as **hypotheses to validate**, not settled guidance:

| Hypothesis | Status | Next Step |
|------------|--------|-----------|
| "Hybrid RRF helps on small corpora" | **Still unsupported.** The small-corpus Hybrid-vs-BM25 contrast does not survive; the 4 survivors there are the temporal/MetadataOnly contrasts, not the hybrid effect | Test at more corpus-size thresholds |
| "Temporal re-ranking of a BM25 candidate list helps" | **Established** (n=87; {BM25+Temporal, Hybrid+Temporal} > {BM25, Hybrid, Hybrid+Metadata, MetadataOnly} by **+0.0989 R@10, 95% cluster CI [+0.069, +0.138]**, surviving query bootstrap, decade-cluster bootstrap and sign test) — **but see the content-blind caveat: `TemporalOnly`, which never reads the query text, is in the winning class and beats BM25 by the identical margin** | Validate on semantic qrels |
| "Hybrid+temporal fusion helps" | **Untestable on this corpus** — α=1.0 removes the hybrid, β=0.5 reduces it to a tiebreak | Re-run with α=0.5 and re-derived per-base temporal constants |
| "Metadata is useless" | Supported (identical to base rankers) | Redesign metadata intent extraction |
| "TemporalOnly outperforms combined rankers" | Supported (highest MRR) but **artifact of qrels alignment** | Diversify qrels temporal intent |
| "Dense underperforms BM25" | **Not established** — retriever verified sound; gap is qrels/truncation contamination | Requires semantic ground truth to adjudicate |

---

## Files
- `evaluation/ablation_rankers.py` — 10 rankers with `index_name` parameter, BM25+Temporal fixed to RRF scale
- `evaluation/run_ablation_matrix.py` — dual-path evaluation + sanity check
- `evaluation/ablation_matrix_results.json` — **current results, n=87**
- `evaluation/ablation_matrix_results_v2.json` — superseded n=90 results, retained for comparison
- `evaluation/check_ranker_distinctness.py` — behavioural within-corpus ranker comparison
- `evaluation/sanity_dense.py` — dense retriever soundness check
- `evaluation/measure_qrel_exclusion.py` — n=90 / n=88 / n=87 comparison
- `evaluation/dryrun_decade_allocation.py` — verifies the fixed decade allocation
- `evaluation/verify_small_qrels_provenance.py` / `small_qrels_provenance.json` — establishes `qrels_small.json` as hand-curated (seed lineage, text rewrites, document evidence, window containment)
- `evaluation/trace_temporal_only_noop.py` / `temporal_only_noop_trace.json` — the `no_year` attribution: no-constraint path is a true no-op, effect traced to one query
- `evaluation/reconcile_period_labels.py` / `period_label_reconciliation.json` — gazetteer vs `temporal_type` cross-check, reference-year evidence, and the add-the-era counterfactual
- `evaluation/q57_disposition.py` / `q57_disposition.json` — the exclude-vs-hand-correct comparison for the broken q57 entry
- `temporal/temporal_parser.py` — corpus-clamped sentinel bounds, `is_constrained`, `corpus_coverage`
- `temporal/period_gazetteer.json` — unchanged; see caveat 12 for why
- `evaluation/qrels_depth_noise.py` / `qrels_depth_noise.json` — measures reference quality as a function of K
- `evaluation/qrels_depth_sensitivity.py` / `qrels_depth_sensitivity.json` — the K ∈ {5,10,20,50} sweep
- `evaluation/rrf_sweep_small_corpus_results.json` — small corpus RRF sweep
- `evaluation/rrf_sweep_results.json` — expanded corpus RRF sweep
- `data/qrels_small.json` — 19 validated queries
- `data/qrels_expanded.json` — 108 entries, 88 scored (q89/q98 removed as unsatisfiable)
- `indexing/index_small_corpus.py` — small index build script (3,543 chunks)
- `evaluation/bonferroni_check.py` — Bonferroni correction analysis
- `CORPUS_COVERAGE_FINDINGS.md` — corpus coverage defect, root cause, and fix

---

## Changelog

**v3.2 (2026-09-29)** — classification-integrity fixes. No result in this report changes.
- **Sentinel year bounds fixed** (`temporal/temporal_parser.py`). `before Y` resolved to `(0, Y−1)` and `after Y` to `(Y+1, 2026)`, both far outside the indexed 1800–1869 data, so the windows *looked* unconstrained when they are not — `before 1808` excludes six of seven decades, it does not exclude nothing. Both sentinels are now clamped to the `configs/config.yaml` span (read from config, not hardcoded).
- **`is_constrained` flag added**, False when a resolved window covers **≥95%** of the corpus year span, separating "did we get a window" from "does the window discriminate". `parse()` also returns `corpus_coverage`. `cluster_breakdown.py` now classifies on this flag.
- **A prior claim in v3.1 is withdrawn.** v3.1 said the ≥95% rule would catch `q13`/`q16` as "effectively unconstrained", having conflated the small corpus (1800–1810) with the expanded one. Measured against the real 70-year span, `q13` is **11.4%** and `q16` **14.3%** — among the *most* discriminating queries in the set. The rule catches exactly **one** query, `q15` (95.7%).
- **Constraint split 72/16 → 71/17.** Only the count column moves. Per-cluster effects, per-query win/loss/tie, the 14 class-level survivors, the 3 flagged disagreements, the 6/8 equivalence classes and the entire K-sweep are **byte-identical**, because the stored per-query metrics are unchanged — the fix alters which queries are *classified* constrained, not what any ranker returned. `TemporalOnly` now reproduces BM25 on **17/17** unconstrained queries (was 16/16), max |Δ Recall| = 0.0000000000.
- **Gazetteer reconciled; `q25` and `q57` relabelled `period` → `none`.** All 6 period-labelled queries cross-checked; 4 resolve, 2 fell through to the no-op branch. The gazetteer was **not** extended, because the evidence says the label is wrong rather than the gazetteer: `q57`'s references are 1829–1839 and lie **0/5** inside Manifest Destiny (1843–1853), and adding the era would drop its Recall@10 from 0.200 to **0.000**; `q25` would drop 1.000 → 0.600. Relabelling touches metadata only (`temporal_type` is never read by retrieval), so no result changes. New caveat: `q25` and `q57` remain substantively broken — their references do not match their own text.

**v3.3 (2026-09-29) — q57 removed; n=88 → n=87.**
- **`q57` ("Manifest Destiny Polk administration") removed as a broken qrels entry.** Its five references are dated 1829–1839, every one predating Manifest Destiny (1843–1853) and the Polk administration (1845–49) by 4–14 years; inspection shows they are Jackson-era partisan polemic that matched on the token *"administration"*. The query and its reference set contradict each other, so no system can be said to answer it correctly.
- **Hand-correction was measured and rejected** (`evaluation/q57_disposition.py`), which is why exclusion was chosen over repair. The corpus *does* contain era-appropriate material (248 "manifest destiny" hits, plus Texas annexation and Polk-era documents), so a corrected set was constructible — but scoping the reference to the era drops q57's own Recall@10 from 0.200 to **0.0000**, because the era-appropriate documents are not reachable by the term matching that built the set. A "correction" would have manufactured a reference no retriever can satisfy. The query is legitimate and should return in the human-qrels round; its reference set needs a human relevance judgment, not a script.
- **Entire pipeline regenerated at n=87** (107 file entries, 87 scored): ablation matrix, equivalence classes (still **6 expanded / 8 small**), class-level significance (still **14 of 15** survivors, 3 flagged disagreements), cluster breakdown, no-op trace, K-sweep (all 4 depths still survive), and `qrel_exclusion_impact.json`.
- **No conclusion changes.** Headline temporal effect +0.0977 → **+0.0989** R@10 (cluster CI [+0.069, +0.138], bounds unchanged). **Every per-decade effect is identical**; only the `no_year` aggregate (+0.0400 → +0.0421) and the all-queries mean move, because the removed q57 was a `no_year` member whose paired difference was exactly 0. Expanded metrics (R@10/MRR): BM25 0.2759/0.3190, Dense 0.0713/0.1227, Hybrid+Temporal 0.3747/0.4941, Final 0.3448/0.4593, TemporalOnly 0.3747/0.4941.

**v3.1 (2026-09-29)** — two open questions closed.
- **Small-corpus qrels provenance established; the "unresolved gap" is withdrawn.** `data/qrels_small.json` is `qrels_original.json` minus `q18`, verbatim, and is **hand-curated by design**. All 19 single-doc seeds from the first committed `qrels.json` survive in the final sets at position 1. Two of the four named corrections are confirmed as text rewrites against `rebuild_qrels.py`'s pre-curation wording — `q1` *"lost pocket book reward"* → *"strayed horse reward advertisement"*, `q5` *"obituaries deaths 1807"* → *"obituaries deaths 1806"* — and **the rewrites track the documents**: `q1`'s `train_1707` is literally a strayed-horse reward notice, and all five of `q5`'s references are dated **1806**. `q4` and `q7` kept their text, so they were corrected on the reference set. All 86 reference ids resolve in the small index and all lie inside 1800–1810. The K-sweep exclusion **stands**, but its reason is now "hand-made, therefore not reproducible", not "provenance unknown". New caveat: the two arms use **different kinds of instrument** and disagree — the hand-curated small corpus supports nothing while the noisier generated expanded corpus yields 14 survivors, which is itself an argument for the human-qrels round.
- **`TemporalOnly`'s no-constraint path is a TRUE NO-OP; the `no_year` cluster is resolved.** `ablation_rankers.py:203-206` zeroes every score and returns the BM25 candidate list without sorting, and `TemporalParser.parse` has no else-branch, no corpus-bounds default and no neutral midpoint. Verified behaviourally: on all 16 parser-unconstrained queries TemporalOnly is **identical to BM25 rank-for-rank** (max |Δ Recall| = 0.0000000000). The `no_year` +0.0400 therefore comes **entirely from the 4 queries the parser did resolve** (+0.2000), and within those only `q20` moves at all (**+0.8**), with `q17`/`q18`/`q19` exact ties. It is one query divided by twenty, not a weakened effect — `no_year` should be read as **carrying no evidence** about the temporal effect rather than as a small positive.
- **Two new caveats from the same trace.** (11) `before Y`/`after Y` use sentinel bounds `0` and `2026`; 7 of 72 constrained queries get a window outside the indexed 1800–1869 span, and `q13`/`q16` (0–1807, 0–1809) are treated as constrained while discriminating nothing. (12) 2 of 6 `no_year` queries labelled `temporal_type: "period"` (`q25`, `q57`) name eras missing from `period_gazetteer.json` and parse to no constraint — the qrels label and the gazetteer disagree.

**v3 (2026-09-28)**
- Corpus span corrected 1800–1900 → **1800–1869 (70 years)**; root cause identified, fixed, not rebuilt
- Query set corrected n=90 → **n=88**; `q89`/`q98` removed as temporally unsatisfiable
- All metrics and CIs regenerated on n=88 (`ablation_matrix_results.json`)
- Added α=1.0 configuration-defect section, cross-referenced to the §3 convergence note
- Added dense retriever soundness verification
- Documented and fixed `run_ablation_matrix.py` reading the wrong qrels for the small arm
- Corpus-span comparison re-based from 10-vs-100 to 10-vs-70 years
- **Significance test replaced**: 95% CI overlap → **paired bootstrap on per-query differences** (50,000 resamples, seed 20260928). The CI-overlap test was invalid for a paired design and was suppressing real effects.
- **Tested at the level of distinct systems, not ranker labels.** The 10 rankers were grouped into **behavioural equivalence classes** (identical ranked top-50 on every scored query *and* identical per-query metrics; `evaluation/equivalence_classes.py`): **6 classes on the expanded corpus, 8 on the small**. Bonferroni is now applied over C(k,2) class contrasts (expanded α = 0.05/15; small α = 0.05/28) instead of 45 label-level pairs, removing tests of duplicate behaviour.
- **"12 of 12" withdrawn and replaced.** The earlier claim that all three temporal rankers beat all four non-temporal rankers at an identical +0.0977 was an artifact of duplicate labels: the four non-temporal rankers are one behaviour, and two of the three temporal rankers are one behaviour. It is really **two** independent class-level contrasts (C2 > C0 and C5 > C0), both +0.0977.
- **"37 survivors" withdrawn and replaced.** The label-level paired bootstrap found 37; at class level this collapses to **14 of 15 expanded contrasts surviving the query bootstrap**, because many of the 37 were duplicate-label versions of the same underlying comparison.
- **Clustered sensitivity added.** Every class contrast now carries a **decade-cluster bootstrap** (resample query decades with replacement) and a **paired sign test**, and is reported as an effect size with a 95% CI instead of a bare p-value. The headline temporal effect (+0.0977 R@10) is confirmed by all three tests, with a cluster CI of **[+0.067, +0.138]** that excludes zero.
- **6 expanded contrasts flagged as not established** because they fail at least one robustness check: `Dense+Temporal` > `Dense` and {temporal} > `Final` fail the sign test; `BM25` > `Dense` and `BM25` > `Dense+Temporal` on **MRR** fail the cluster bootstrap (threshold-boundary).
- **Small corpus cluster bootstrap flagged as degenerate**: its queries form only 3 decade clusters, one holding a single query, so the cluster test is uninformative there and the small corpus is not taken to contradict the expanded result.
- **"Functionally equivalent" convergence claim withdrawn**: `BM25+Temporal` and `Hybrid+Temporal` are byte-identical on 88/88 queries, but `TemporalOnly` is behaviourally distinct. Metrically indistinguishable ≠ behaviourally identical.
- **`Final` (C3) separation from C2 re-diagnosed; the earlier explanation was wrong.** The split is caused by the **blend weights** (temporal share 20% vs C2's 41.7%), not by the metadata term. Zeroing `Final`'s metadata weight and renormalizing leaves its output **bit-identical** (18/88 vs C2); setting its weights to C2's collapses it to **88/88 identical**. C3 is the same architecture as C2 at a lower temporal weight, so the classes are partly a weight-sensitivity map.
- **"Metadata is inert" made precise and corrected in emphasis.** Metadata is constant within the pool on **88/88** queries, but not by design: 82 queries take a neutral default while the 6 queries that *do* yield a `periods` list (`q17`–`q20`, `q71`, `q76`) cannot discriminate because **`historical_period` is unpopulated on every indexed document**. The metadata channel has never actually been exercised — the distinguishing feature of the `Final` configuration is untested, not proven useless.
- **Clusters clarified**: the 8 expanded clusters are 7 decades (9–11 queries each) plus a `no_year` catch-all of 20. `no_year` is heterogeneous — 14 non-temporal + 6 era-named, only 4 of 20 with no resolved intent — so "no literal year" ≠ "no temporal intent".
- **Per-cluster and per-query breakdown added**: the temporal effect is positive in all 8 clusters but ~2–4× weaker in `no_year`; `BM25 > Dense` is exactly +0.0000 in the 1820s and 1840s and largest in `no_year` (+0.3800), the one place with no temporal confound. The temporal ranker **never loses** — 23 improved / 65 unchanged / 0 worse out of 88.
- **Reference-depth (K) sensitivity added** (`evaluation/qrels_depth_sensitivity.py`, K ∈ {5,10,20,50}). K=5 reproduces `qrels_expanded.json` **exactly** (0/108). No conclusion changes at any K; all three tests pass at every depth. The recall decline is a **denominator artifact** — the absolute hit gain *grows* 4.3× (+0.489 → +2.091) — while the BM25-vs-Dense gap is 1.7× more depth-sensitive than the temporal effect. Larger K **adds lexical noise** (41% of the K=50 reference is admitted on a single shared term), so this **bounds** the truncation effect without fixing it.
- **Small corpus excluded from the K sweep**: `qrels_small.json` is not reproducible at K=5 by any generator in the repo (19/19 mismatches, unchanged after restricting to the small index), so a sweep over it would not be controlled.
- The old claim "the only robust finding is that Dense is worse than everything" remains **withdrawn** — at class level 5 of the 14 expanded survivors do not involve Dense, and they include the headline temporal effect.

**v2 (2026-09-15)** — original release. Contained a 100-year corpus claim that was
incorrect, and metrics computed on 90 queries including two with impossible labels.
