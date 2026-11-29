# Audit: Raw-Score-Merge Bug Pattern in the Evaluation Pipeline

**Date**: 2026-09-26 (re-verified and mechanised 2026-09-26, second pass)
**Question, answered directly**: does `metrics.py`, `bootstrap_significance.py`,
`ablation_rankers.py`, or any qrels-construction script merge multi-retriever
candidates by raw score anywhere?

## ANSWER: NO. Confirmed clean.

None of them merge multi-retriever candidates by raw score. The only
multi-retriever fusion in the entire pipeline is `search_hybrid`, and it
converts both components to Reciprocal Rank Fusion (`1/(k+rank)`) *before*
combining. The one script that did contain the bug —
`evaluation/build_annotation_pools.py` — was the annotation-pool builder, and
its v1 version was fixed; it is not part of the main evaluation pipeline.

**Method (reproducible, not prose review):**
`python evaluation/audit_raw_score_merge.py` — static analysis over the Python
AST. It enumerates every score-keyed `sorted()`/`.sort()`, resolves the list
being sorted back through local variable assignments *within the enclosing
function*, and reports which retriever produced each element. It then confirms
RRF discipline and flags cross-retriever score comparisons separately. Exit 0
= clean, exit 1 = violation. The 13 attributions it prints were each checked
against the source by hand and match.

---

## Per-file verdicts

| File | Verdict | Why |
|---|---|---|
| `evaluation/metrics.py` | **Clean** | Contains **no sort and no merge at all**. Consumes an already-ranked list and computes P@k / Recall@k / MRR. Nothing to be biased. |
| `evaluation/bootstrap_significance.py` | **Clean** | Same: no sort, no merge. Resamples per-query metric vectors. |
| `evaluation/ablation_rankers.py` | **Clean** | 13 score sorts, every one over a **single-source** list. See table below. |
| `retrieval/hybrid.py` | **Clean** | The only fusion point, and it is rank-based. Both components converted to RRF at lines 33 and 50 *before* the sum at line 54. |
| `ranking/shared_hybrid.py` | **Clean** | Defines `SHARED_FETCH_SIZE = 50` only. No merge logic. |
| `evaluation/build_annotation_pools.py` | **Was buggy (v1); now correct** | v1 merged the three lists and took top-20 by raw score. v2 takes the **union** of each retriever's top-K. This is the only file that ever had the bug. |
| `evaluation/generate_expanded_qrels.py` | **Clean** | Sorts by its own `overlap` field, brute-force over the full corpus. No retriever involved. |
| `evaluation/generate_independent_qrels.py` | **Clean** | Same. |
| `evaluation/generate_qrels.py`, `build_small_qrels.py`, `rewrite_qrels.py` | **Clean** | No retriever calls, no score sorts. |
| `evaluation/expand_qrels.py`, `rebuild_qrels.py` | **Clean** | Each issues a **single** `client.search()` and thresholds on `_score` from that one query. Single retriever, single scale. |

### `ablation_rankers.py` — all 13 sorts, resolved

| Line | Function | List sorted | Source | Verdict |
|---|---|---|---|---|
| 29 | `rank_bm25` | `res` | `search_bm25` | safe — one scale |
| 36 | `rank_dense` | `res` | `search_dense` | safe — one scale |
| 44 | `rank_hybrid` | `res` | `search_hybrid` | safe — already RRF |
| 56, 69 | `rank_hybrid_temporal` | `hybrid_res` | `search_hybrid` | safe — one fused list, RRF + temporal |
| 97 | `rank_hybrid_metadata` | `hybrid_res` | `search_hybrid` | safe |
| 137 | `rank_final` | `hybrid_res` | `search_hybrid` | safe |
| 148, 171 | `rank_bm25_temporal` | `bm25_res` | `search_bm25` | safe — and BM25 is explicitly converted to RRF at lines 150–155 (the v2 fix) |
| 182, 195 | `rank_dense_temporal` | `dense_res` | `search_dense` | safe — one scale |
| 213 | `rank_temporal_only` | `candidates` | `search_bm25` | safe — BM25 pool re-sorted by temporal, not merged |
| 233 | `rank_metadata_only` | `candidates` | `search_bm25` | safe — same |

No function in this file concatenates two different retrievers' results and
then sorts. The temporal and metadata rankers *re-sort* a single retriever's
output by a different criterion, which is legitimate and is not a merge.

### `build_annotation_pools.py` — the one deliberate multi-retriever site

Line 105 concatenates `bm25 + dense + hybrid`. It is **not** followed by a
sort-and-truncate:

- Line 106 calls `deduplicate_candidates()`, which deduplicates by
  `canonical_parent_doc_id` and returns a list. No ordering by score.
- Lines 110–127 build the display order by **round-robin** across the three
  retrievers, so display position encodes no retriever's ranking.
- Lines 133–137 build the scored sidecar with each retriever's score stored
  **separately per retriever**, never summed or compared across scales.

**One residual, disclosed for completeness:** line 92,
`if r['score'] > seen[canonical_pid]['score']`, compares raw scores across
retrievers to decide which duplicate record object to retain. This **cannot**
affect pool membership (the union at line 105 is unconditional), display
order, ranking, or the scored sidecar — all of which are computed
independently. It only picks which of two records for the same canonical
document is kept, which can affect the `text` shown if two retrievers returned
different chunks for the same canonical parent. It is cosmetic, not a ranking
input, and it is on the record here rather than silently tolerated.

---

## Separate finding this audit did surface (NOT a raw-score merge)

`ranking/normalization_stats.json` has `dense_std = 0.005126`, which is an
**RRF-scale** standard deviation, but `rank_hybrid_temporal`,
`rank_hybrid_metadata`, `rank_dense_temporal` and `rank_bm25_temporal` all
reuse it to scale temporal adjustments. Consequences:

- For the RRF-based rankers the temporal term is ~1.34× the base signal, so
  they are effectively temporal-dominant with base score as tiebreak.
- For `rank_dense_temporal` the ratio is 0.18, so temporal can rarely reorder
  anything.

This is a **calibration** defect, not a merge defect, and it is documented in
`ABLATION_MATRIX_REPORT_V3.md` and `TEMPORAL_RERANKING_FINDING_REPORT.md`.
`evaluation/compute_norm_stats.py` is referenced but absent from the repo, so
the constants are not currently reproducible.

---

## Reproduce

```
python evaluation/audit_raw_score_merge.py     # exit 0 = clean
```
