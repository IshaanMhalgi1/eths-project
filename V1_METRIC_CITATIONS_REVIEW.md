# V1-Derived Metric Citations — Review Required

**Generated**: 2026-10-11 | **Purpose**: Identify all Dense/graded-metric numbers in reports that come from the v1 buggy pool, so they can be removed or explicitly labeled INVALID.

---

## Background

The v1 pilot (10 queries, 158 judgments, two raters) had a **pool-construction bug**: the candidate pool was effectively BM25's top-20 rather than the union of BM25/Dense/Hybrid top-20s. This invalidated **every Dense measurement in v1** (and by extension, Hybrid, Hybrid+Temporal, Dense+Temporal, etc. that depend on the Dense component).

The v1 graded-metric table in `HUMAN_QRELS_VALIDATION.md` §4 (lines 150–159) presents "corrected numbers" that **only fixed the canonical-ID matching bug** — the union-pool bug was NOT fixed in those numbers. They remain biased against Dense.

The v2 single-rater table (§6d, lines 371–378) uses the corrected union pool but has **no reliability estimate** (κ=null).

---

## Citations to Review / Remove / Label INVALID

### HUMAN_QRELS_VALIDATION.md — §4 "Corrected Results" (v1 buggy pool)

| Line | Content | Status |
|------|---------|--------|
| 150 | `BM25 0.479 0.320 0.368 0.800` | **INVALID — buggy pool** |
| 151 | `Dense 0.490 0.307 0.348 0.900` | **INVALID — buggy pool** |
| 152 | `Hybrid 0.511 0.362 0.396 0.850` | **INVALID — buggy pool** |
| 153 | `Hybrid+Temporal 0.482 0.328 0.362 0.775` | **INVALID — buggy pool** |
| 154 | `Hybrid+Metadata 0.511 0.362 0.396 0.850` | **INVALID — buggy pool** |
| 155 | `Final 0.514 0.351 0.416 0.775` | **INVALID — buggy pool** |
| 156 | `BM25+Temporal 0.448 0.297 0.351 0.725` | **INVALID — buggy pool** |
| 157 | `Dense+Temporal 0.494 0.294 0.339 0.900` | **INVALID — buggy pool** |
| 158 | `TemporalOnly 0.398 0.270 0.318 0.725` | **INVALID — buggy pool** |
| 159 | `MetadataOnly 0.479 0.320 0.368 0.800` | **INVALID — buggy pool** |

**Action**: Replace entire §4 table with a note: *"The v1 graded metrics used a buggy pool (BM25-only top-20). See §6c for valid pool metrics from v2 single-rater. Two-rater metrics await double-annotation round."*

### HUMAN_QRELS_VALIDATION.md — §5 Paired Bootstrap CIs (v1 buggy pool)

Lines 170–195: All bootstrap CIs derived from the buggy pool metrics above.
**Action**: Label entire §5 as INVALID or remove.

### HUMAN_QRELS_VALIDATION.md — §6d v2 Single-Rater (valid pool, no reliability)

Lines 371–378: Valid pool, but single-rater. Already labeled correctly in the doc.
**Action**: Keep but ensure every citation says "single-rater, no agreement estimate".

### README.md — Line 234

```
Retrieval metrics on those labels (graded, n=10, no threshold): Hybrid 0.529 nDCG@10, Final 0.520, Hybrid+Temporal 0.502, BM25 0.498, BM25+Temporal 0.490, TemporalOnly 0.439, Dense+Temporal 0.426, Dense 0.421
```

**Action**: Add disclaimer: *"These are v2 single-rater numbers (no reliability estimate). Two-rater metrics pending."*

### ABLATION_MATRIX_REPORT_V3.md — Lines 305–308, 345

These are from the main 88-query ablation (term-overlap qrels), NOT from human qrels. **No action needed** — different evaluation.

### TEMPORAL_RERANKING_FINDING_REPORT.md — Lines 259–263, 404

These are from the 88-query ablation with term-overlap qrels. **No action needed** — different evaluation.

### evaluation/human_qrels_graded_metrics_v1_tw_orater_BUGGY_POOL.json

**✅ DONE**: Renamed from `human_qrels_graded_metrics_v1_tw_orater.json`. This file contains the buggy-pool per-query metrics.
**Action**: No further action needed — file renamed and marked.

### evaluation/human_qrels_graded_metrics_v2_singlerater.json

Valid pool, single-rater.
**Action**: Keep, ensure filename and internal metadata reflect `n_raters: 1`.

---

## Summary of Required Edits

| File | Change |
|------|--------|
| `HUMAN_QRELS_VALIDATION.md` | Replace §4 table + §5 with invalidation notice; keep §6d with single-rater label |
| `README.md` line 234 | Add single-rater disclaimer |
| `evaluation/human_qrels_graded_metrics_v1_tw_orater_BUGGY_POOL.json` | ✅ Renamed; contains buggy-pool metrics |
| `evaluation/human_qrels_results.json` | Check if it contains v1 buggy numbers; label if so |

---

## What Remains Valid

- Main ablation matrix (88 queries, term-overlap qrels, Bonferroni-corrected) — **unaffected**
- Temporal reranking finding (+0.0977 R@10, cluster CI) — **unaffected**
- Corpus coverage findings (1800–1869) — **unaffected**
- Annotation history audit (this session) — **new, valid**
- v3 annotation guidelines, double-annotation prep, and audit — **new, complete (with documented deviations)**