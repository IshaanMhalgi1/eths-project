# ETHS Annotation Package — Standalone

**Version**: v3 | **Date**: 2026-10-11
**Default mode**: `?dates=hidden` (publication year NOT shown)

---

## Contents

```
annotation_package/
├── data/
│   └── annotation/
│       ├── annotation_pools.json   # Score-free candidate pools (10 queries, 183 candidates)
│       └── index.html              # Blind annotation UI (no retriever scores, shuffled order)
```

---

## Quick Start

1. **Serve the package** (requires Python 3):
   ```bash
   cd annotation_package/data/annotation
   python -m http.server 8080
   ```

2. **Open in browser** (dates HIDDEN by default):
   - Annotator 1: `http://localhost:8080/?dates=hidden`
   - Annotator 2: `http://localhost:8080/?dates=hidden` (separate browser/profile)

3. **Annotate**:
   - Select your annotator number (1 or 2)
   - Read the query, judge each candidate on **topical relevance only** (0 / 1 / 2)
   - **Do not** factor in the document's publication year (hidden by default)
   - **Do not** consult external sources or confer with the other annotator

4. **Export** when done:
   - Click "Export JSON" button
   - Save as `annotation_v3_annotator{N}.json`
   - Deliver to study coordinator

---

## URL Parameters

| Parameter | Values | Default | Description |
|-----------|--------|---------|-------------|
| `dates` | `hidden` \| `visible` | `hidden` | Show/hide publication year in candidate cards |

**The `dates` mode and export timestamp are written into each export file for audit.**

---

## Blind Protocol (Enforced by UI)

- ✅ Retriever names and scores **hidden** (stripped from `annotation_pools.json`)
- ✅ Candidate order **shuffled** per (query, annotator) seed — no ranking signal
- ✅ No external search — judge only what is shown
- ✅ No conferring — discuss only after both exports complete

---

## Guidelines

See `ANNOTATOR_GUIDELINES_V3.md` (in the main repo) for:
- Grade definitions (0 / 1 / 2) with examples
- Topical relevance ≠ period conformance separation rule
- Date display: HIDDEN by default
- Grade thresholds: ≥1 = relevant (primary), ≥2 = highly relevant (secondary)
- Limitations: year strings in passage text; annotator awareness of hypotheses

---

## Data Format

### `annotation_pools.json`
```json
{
  "queries": [
    {
      "query_id": "q10",
      "query_text": "tax land assessment 1804 to 1808",
      "temporal_type": "range",
      "corpus": "small",
      "candidates": [
        {
          "canonical_parent_doc_id": "train_539",
          "text": "...",
          "metadata": {
            "publication_year": 1806,
            "historical_start": 1804,
            "historical_end": 1808,
            "historical_period": null,
            "location": "..."
          }
        }
      ]
    }
  ]
}
```

### Export Format (`annotation_v3_annotator{N}.json`)
```json
{
  "version": "1.0",
  "annotator": 1,
  "export_date": "2026-10-11T14:30:00.000Z",
  "date_display_mode": "hidden",
  "queries": [
    {
      "query_id": "q10",
      "candidates": [
        {
          "canonical_parent_doc_id": "train_539",
          "relevance_annotator1": 2,
          "relevance_annotator2": null,
          "relevance_final": null,
          "notes_annotator1": "",
          "notes_annotator2": ""
        }
      ]
    }
  ]
}
```

---

## Verification Checklist (for Coordinator)

Before annotation:
- [ ] `annotation_pools.json` contains no `bm25`, `dense`, `hybrid`, `rrf`, `score`, or `retriever` fields in candidate objects
- [ ] UI loads at `http://localhost:8080/?dates=hidden` with no year visible
- [ ] Both annotators can select their number and annotate independently

After annotation:
- [ ] Each export has `date_display_mode: "hidden"` and `export_date` timestamp
- [ ] All 183 candidates labeled per annotator
- [ ] No `relevance_annotator{N}` fields are `null`

---

## No Repository Access Required

This package is **self-contained**. Annotators only need:
1. The `annotation_package/` folder
2. Python 3 (for `http.server`)
3. A web browser

No git, no repo clone, no OpenSearch, no API keys.