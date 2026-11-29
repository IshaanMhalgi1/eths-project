# ETHS Annotation Guidelines — v3 (Double-Annotation Round)

**Version**: 3.0 | **Date**: 2026-10-11 | **Status**: Ready for Annotator 1 & 2
**Pool**: `data/annotation_pools_v3.json` (22 queries, 490 candidates, union-of-top-20s, scores hidden; q21 excluded as calibration-only)
**Date-display mode**: HIDDEN by default (`?dates=hidden`); override with `?dates=visible` for context only

---

## 1. What You Are Judging — ONE TASK ONLY

Each query represents an **information need** about U.S. history 1800–1869. You will see ~7–30 candidate passages per query. For each candidate, judge:

> **Does this passage help answer the query's information need?**

**This is the ONLY judgment task.** You assign a topical relevance grade (0 / 1 / 2). Period conformance is computed automatically from metadata afterward — **do not factor it into your grade**.

---

## 2. The Three Grades — Definitions + Examples

| Grade | Label | Definition | Example |
|-------|-------|------------|---------|
| **2** | **Highly relevant** | Directly answers the query's core question. Contains specific facts, names, dates, or evidence the user is seeking. | Query: *"Cherokee removal 1838 Trail of Tears"* → A passage quoting the Treaty of New Echota, naming Principal Chief John Ross, giving the 1838 departure date, or describing the forced march. |
| **1** | **Partially relevant** | On-topic and useful but incomplete. Provides background, context, or a partial answer. May address a sub-question or only one aspect. | Same query → A passage about Cherokee agriculture in 1830, or Georgia land lottery laws of 1832, or a general description of Indian Removal Act (1830) without the 1838 events. |
| **0** | **Not relevant** | Does not help answer the query. May share keywords but is off-topic, wrong entity, or too generic. | Same query → A passage about the 1830 Indian Removal Act debates in Congress *without* Cherokee specifics, or the 1860s Navajo Long Walk, or a modern museum exhibit description. |

**When in doubt**: Prefer 1 over 0 if the passage is on-topic; prefer 2 over 1 only if it directly supplies the sought fact/evidence.

---

## 3. Topical Relevance ≠ Period Conformance — Separation Rule

> **Your grade measures TOPICAL RELEVANCE ONLY. Period conformance is a SEPARATE, metadata-derived variable.**

- A passage **outside the query's named period** can be **grade 2** if it directly answers the need (e.g., an 1840s memoir recounting 1812 events; an 1869 retrospective on 1850s Kansas).
- A passage **inside the query's named period** can be **grade 0** if it does not answer the need (e.g., an 1813 letter about crop prices when the query is "War of 1812 naval battles").
- **Do not penalize** a passage solely because its publication date falls outside the query's named years.
- **Do not reward** a passage solely because its date matches the query's named years.

**In practice**: Read the query, understand the question, then judge each passage on whether it helps answer *that question*. The publication year is **not shown by default** — it is hidden to prevent implicit period-conformance bias.

**Post-annotation**: We compute a binary `period_conform` flag per (query, candidate) from `metadata.publication_year` vs. the query's named temporal scope. This is used for analysis, not for your judgment.

---

## 4. Blind Protocol — Do Not Consult Retriever Output

- **Scores are hidden.** The UI no longer shows BM25, Dense, or Hybrid scores. Do not attempt to reconstruct them.
- **Order is shuffled.** Candidates are presented in a randomized order per (query, annotator) seed. The order carries no ranking signal.
- **Do not search** for the candidates in the corpus or in external sources to "verify" them. Judge only what is shown.
- **Do not discuss** candidates with the other annotator until both exports are complete.

This is a **double-blind** round: Annotator 1 and Annotator 2 judge the *same* candidates independently.

---

## 5. Date Display — HIDDEN by Default

The UI displays **publication year HIDDEN by default** for the labeling pass.

- **Default mode**: `?dates=hidden` (or no parameter) → year not shown
- **Optional override**: `?dates=visible` → year shown for context only
- The mode is fixed per session via URL parameter; **no toggle during annotation**.
- The chosen mode (`visible`/`hidden`) and export timestamp are written into each export file for audit.

**Rationale**: If annotators see the year, they may implicitly factor period conformance into topical relevance. Hiding it forces pure topical judgment. Period conformance is computed from metadata afterward as a separate variable.

---

## 6. Practical Notes

- **Work query by query.** Finish all candidates for one query before moving to the next.
- **Use all three grades.** The v1 data showed straight-lining was not a problem, but using only 0/2 wastes the scale.
- **No free-text notes required**, but you may jot private notes if they help you stay consistent.
- **Pace**: ~20 seconds per judgment at the 3-point scale. With 490 candidates across 22 queries, expect ~2.7 hours total per annotator. Split across 2–3 sessions if needed.
- **Export**: When done, click "Export" in the UI. The file saves to your browser; move it to `data/annotation_v3_annotator{N}.json`.

---

## 7. Grade Threshold for "Relevant" (Fixed Before Annotation)

| Metric | Threshold | Rationale |
|--------|-----------|-----------|
| Binary relevance (for Recall, MRR, etc.) | **≥ 1** (grades 1 and 2 both count as "relevant") | Partial relevance is still relevance; excluding grade 1 discards signal. |
| High-precision relevance | **≥ 2** (grade 2 only) | Reported alongside for precision-focused analyses. |

**Both thresholds are reported in all metric tables.** Weighted κ (linear weights) is reported alongside unweighted κ.

---

## 8. Quick Reference Card

```
TOPICAL RELEVANCE ONLY — Period conformance is computed separately.

GRADE 2: "This *is* the answer." (Direct evidence, specific fact)
GRADE 1: "This *helps* with the answer." (Context, background, partial)
GRADE 0: "This does *not* answer it." (Off-topic, wrong entity, too vague)

DATE RULE: Judge by *information need*, not by publication year match.
BLIND: No scores, no order signal, no external search, no conferring.
DATE MODE: HIDDEN by default (?dates=hidden); override ?dates=visible.
THRESHOLDS: ≥1 = relevant (primary); ≥2 = highly relevant (secondary).
KAPPA: Both unweighted and linear-weighted reported.
```

---

## 9. Limitations (For Analysts, Not Annotators)

1. **Year strings in passage text**: Even with `?dates=hidden` hiding the metadata `publication_year`, candidates may contain explicit year mentions in their text (e.g., "In 1838, the Cherokee..."). Annotators cannot be blinded to these. The `period_conform` metadata flag captures the structured date, but textual years remain visible.

2. **Annotator awareness of study hypotheses**: Annotators may know (or infer) that the study investigates BM25 vs Dense and temporal reranking. This could introduce demand characteristics. Mitigation: (a) blind protocol hides retriever identity and scores; (b) shuffled order; (c) no feedback during annotation. Cannot be fully eliminated.