# Corpus Coverage Defect — Findings and Corrections

**Date:** 2026-09-27
**Status:** Root cause fixed in code. Corpus **not** rebuilt (on hold pending scope decision).
**Master reports:** intentionally left unedited. Affected claims are listed in
[Claims requiring correction](#claims-requiring-correction) for a later pass.

---

## 1. Summary

The expanded corpus was built to span 1800–1900 but contains documents only from
**1800–1869**. The cause is a truncation bug in the corpus build, not a limit of
the source data. **273,010 documents dated 1870 or later exist upstream and were
silently discarded.**

Separately, the expanded-corpus ablation contains a **degenerate ranker
configuration**: the `Hybrid` configuration is pure BM25, and `Hybrid+Temporal`
is behaviourally identical to `TemporalOnly`. The reported architecture results
on the expanded corpus do not test the architecture they are attributed to.

The headline temporal-reranking gain is **not** an artifact. It was re-measured
on a label-cleaned query set and holds.

---

## 2. Root cause

`preprocessing/preprocess_expanded.py` selected documents in **ascending decade
order** and then applied a **single global cap break**:

```python
for d in decades:              # 1800s, 1810s, ... ascending
    selected_docs.extend(...)

for doc in selected_docs:
    all_chunks.extend(process_document(doc))
    if len(all_chunks) >= MAX_CHUNKS:
        break                  # <-- aborts the whole loop
all_chunks = all_chunks[:MAX_CHUNKS]
```

The corpus filled up while processing the 1860s. The `break` fired, and the
1870s–1920s were never processed. The per-decade balancing that the script
computed correctly beforehand was discarded by this one statement.

### Why nothing raised an alarm

The validation step iterated only the decades that appeared in the output:

```python
actual_decades = defaultdict(int)   # built from produced chunks only
for d in sorted(actual_decades):    # a zero-chunk decade is absent here
    ...
```

A decade with **zero** documents never enters `actual_decades`, so it can never
be reported as sparse or missing. The build reported a clean summary while
missing 62% of the in-range material.

The script does print `Documents per decade (1800-1900)` before sampling, which
would have shown 58,998 documents available in the 1870s immediately before
discarding them. That output was never captured into the reports.

### Upstream data is sufficient

Per-decade counts measured by streaming the `publication_date` column of
`Bhawna/ChroniclingAmericaQA` (train split, 439,302 rows, all dated):

| Decade | Source docs | In built corpus |
|---|---|---|
| 1800s | 3,543 | present |
| 1810s | 4,016 | present |
| 1820s | 8,084 | present |
| 1830s | 18,864 | present |
| 1840s | 32,154 | present |
| 1850s | 46,996 | present |
| 1860s | 52,635 | present |
| **1870s** | **58,998** | **0** |
| **1880s** | **64,114** | **0** |
| **1890s** | **55,983** | **0** |
| 1900s–1920s | 84,915 | 0 (excluded by `CORPUS_END_YEAR`) |

The 1870s alone (58,998) is larger than the entire built corpus (49,933).

---

## 3. Fixes applied

All in `preprocessing/preprocess_expanded.py`.

**a. Per-decade chunk budget replaces the global cap break.**
Documents are now processed under a per-decade target, so no decade can consume
another's allocation. The global `break` and the `all_chunks[:MAX_CHUNKS]`
slice are removed.

**b. Allocation is scaled to fit the cap.**
The min-plus-proportional allocation can overshoot `MAX_CHUNKS` because every
decade is guaranteed a floor before the remainder is distributed. Targets are
now scaled down proportionally so the budgets sum to at most `MAX_CHUNKS`.

**c. Coverage validation checks expected decades, not just present ones.**
The check now derives decades from `CORPUS_START_YEAR`/`CORPUS_END_YEAR`,
reports any decade that produced zero chunks, and raises `SystemExit` rather
than writing a corpus that does not span its configured range.

### Verification

`evaluation/dryrun_decade_allocation.py` replays the fixed allocation against
the measured source distribution:

| Decade | Source docs | Chunk budget | Share |
|---|---|---|---|
| 1800s | 3,543 | 3,000 | 6.0% |
| 1810s | 4,016 | 3,000 | 6.0% |
| 1820s | 8,084 | 3,000 | 6.0% |
| 1830s | 18,864 | 4,144 | 8.3% |
| 1840s | 32,154 | 4,950 | 9.9% |
| 1850s | 46,996 | 5,850 | 11.7% |
| 1860s | 52,635 | 6,192 | 12.4% |
| **1870s** | **58,998** | **6,578** | **13.2%** |
| **1880s** | **64,114** | **6,888** | **13.8%** |
| **1890s** | **55,983** | **6,395** | **12.8%** |
| **Total** | **345,387** | **49,997** | |

Zero empty decades, none below 5%, total within `MAX_CHUNKS=50000`.

**`MAX_CHUNKS=50000` was never the binding constraint** — the early break was.
A corrected rebuild at the existing cap produces roughly the same 50,000-chunk /
~482 MB artifact, now spanning 1800–1890. The residual trade-off is per-decade
density: the 1870s would hold 6,578 of 58,998 available documents (11%), so any
rebuilt corpus remains sampled and must be described as such.

---

## 4. Evaluation re-measurement

`evaluation/measure_qrel_exclusion.py`. Metric definitions copied verbatim from
`evaluation/rrf_sweep.py`. Harness validated: BM25 over the full set reproduced
the stored `MRR=0.322293` and `Recall@10=0.271111` to 1e-6.

### Query sets

`data/qrels_expanded.json` holds 110 entries, of which **20 have empty
`relevant_doc_ids`**. `rrf_sweep.py:23` and `grid_search.py:26` already filter
with `if q.get('relevant_doc_ids')`, so the stored metrics were always computed
on **n=90**, not 110.

Two of the 90 scored queries carry **temporally impossible labels**:

| Query | Text | Type | Labels point to |
|---|---|---|---|
| `q89` | women suffrage movement 1870s | `range` | 5 docs dated 1802–1867 |
| `q98` | bicycle craze transportation 1880s | `range` | 5 docs dated 1802–1867 |

Both are `range`-type queries. With no parseable year, qrel generation fell back
to raw term-overlap matching and labelled pre-1869 documents as relevant to
1870s/1880s topics. The other 18 late-decade queries produced no references at
all and were already excluded by the filter. Clean set is therefore **n=88**.

### Results

| Ranker | MRR n=90 | MRR n=88 | Δ | R@10 n=90 | R@10 n=88 | Δ |
|---|---|---|---|---|---|---|
| BM25 | 0.3223 | 0.3183 | −0.0040 | 0.2711 | 0.2750 | +0.0039 |
| Hybrid | 0.3223 | 0.3183 | −0.0040 | 0.2711 | 0.2750 | +0.0039 |
| Hybrid+Temporal | 0.4915 | 0.4913 | −0.0002 | 0.3667 | 0.3727 | +0.0060 |
| BM25+Temporal | 0.4915 | 0.4913 | −0.0002 | 0.3667 | 0.3727 | +0.0060 |
| TemporalOnly | 0.4915 | 0.4913 | −0.0002 | 0.3667 | 0.3727 | +0.0060 |
| Final | 0.4579 | 0.4570 | −0.0009 | 0.3378 | 0.3432 | +0.0054 |

**The temporal gain is robust.** It holds at essentially identical magnitude on
the label-cleaned set (MRR 0.4913 vs BM25 0.3183). All deltas are within ±0.006,
and Recall@10 rises slightly when the two mislabelled queries are removed. The
gain is not an artifact of the bad labels.

---

## 5. Degenerate ranker configuration (expanded corpus)

`evaluation/check_ranker_distinctness.py` compares actual ranked document lists
across all 88 scored queries, not just the metrics:

| Comparison | Identical top-50 | Identical top-10 |
|---|---|---|
| BM25 vs Hybrid | **88/88** | **88/88** |
| Hybrid+Temporal vs BM25+Temporal | **88/88** | **88/88** |
| Hybrid+Temporal vs TemporalOnly | 26/88 | 74/88 |
| BM25 vs TemporalOnly | 17/88 | 19/88 |

**`Hybrid` is not hybrid on the expanded corpus.**
`CORPUS_CONFIG['expanded']['hybrid']['alpha'] = 1.0` (`ablation_rankers.py:252`),
which assigns full weight to BM25 and zero to dense. The expanded `Hybrid` row
reproduces BM25 exactly. Dense retrieval contributed nothing to that
configuration.

**`Hybrid+Temporal` is `TemporalOnly` in practice.** The two agree in the top-10
on 74/88 queries and produce identical metrics to four decimals; where the full
top-50 differs, the swapped documents are non-relevant, so top-10 metrics are
unaffected. The temporal adjustment dominates the relevance score, which is
consistent with the RRF-scale hybrid score (~1/60) being small relative to the
z-scored temporal adjustment.

**Consequence for the reported architecture.** `Final`, which uses
`w_hybrid=0.7`, scores *below* `Hybrid+Temporal` (0.4570 vs 0.4913 MRR). With
the hybrid component reduced to BM25 and then dominated by temporal re-ranking,
the expanded results do not support a claim about hybrid-plus-temporal
architecture. They support a claim that temporal re-ranking of a BM25 candidate
list helps substantially on this corpus.

Dense retrieval is also weak on the expanded corpus (Recall@10 0.0711 vs BM25
0.2711). Because `alpha=1.0` zeroed it out of the `Hybrid` configuration, that
weakness was masked rather than surfaced. Uninvestigated; see open questions.

---

## 6. Claims requiring correction

Left unedited pending a decision on rebuild scope. Locations for a later pass:

**`README.md`**
- L228–230 — "Expanded corpus from 10-year (1800–1810, ~2,000 chunks) to full
  19th century (1800–1900, 50,000 chunks)". Actual span is 1800–1869.
- L259 — "Temporal reranking is STRONGLY POSITIVE". Supported by the
  measurement, but the effect is temporal re-ranking of BM25, not a
  hybrid-plus-temporal architecture (§5).
- L214 — qrels lexical-bias caveat should additionally name `q89`/`q98`.

**`ABLATION_MATRIX_REPORT_V3.md`**
- L105 — "100-year (1800–1900) | 90". Actual span is 70 years.
- L186 — "Expanded: 1800–1900".
- L196 — expanded-corpus column header.
- L250 — the convergence of Hybrid+Temporal / BM25+Temporal / TemporalOnly is
  already noted in the report, which is good; it should be extended to state that
  `Hybrid` ≡ BM25 and explain the `alpha=1.0` cause.

**`TEMPORAL_RERANKING_FINDING_REPORT.md`**
- L136 — "100-year corpus (1800–1900)".
- L171 — "Expanded corpus: 1800–1900, 50,000 chunks (stratified by decade)". The
  sampling was stratified but truncated; the 1870s–1890s strata were never
  built.
- L203–205 — "Temporal range of docs | 100 years". Actual: 70 years.
- L261 — vocabulary-drift experiment rationale rests on 1800–1900 coverage.

**`ETHS_PROJECT_CONTEXT.md`**
- L80, L159 — corpus expansion described as 1800–1900.

**Also incorrect:** `configs/config.yaml` declares `corpus_end_year: 1900`, which
the current artifact does not satisfy. The sparse-decade claim in `README.md`
describes the 1870s–1890s as thin; they are **unmeasured**, not measured at zero.

---

## 7. Open questions

1. **Rebuild scope** — on hold. Options: rebuild at 50k (all ten decades, same
   artifact size, thinned per decade); full 345,387-document rebuild (~3.3 GB,
   ~7× embedding time); or reframe to 1800–1869 and abandon the 1800–1900 scope.
2. **Dense retrieval quality** — Recall@10 0.0711 on expanded is far below BM25.
   Masked by `alpha=1.0`; causes not yet investigated.
3. **qrel generation** — `evaluation/generate_expanded_qrels.py` matches on term
   overlap while ignoring the query's temporal intent, which is what produced the
   impossible `q89`/`q98` labels. The 20 empty-reference queries suggest the
   matcher also fails outright for `explicit_year` queries. Needs a fix
   independent of the corpus rebuild.
4. **`data/chunks.jsonl` vs `data/chunks_expanded.json`** — byte-identical
   (SHA256 `FD4FC903…EBCF7`). The "expanded" artifact was never distinct from the
   base one, so the expansion never produced a separate corpus file.
4b. **`data/qrels.json` vs `data/qrels_expanded.json`** — also byte-identical
   (SHA256 `6593FFBF…6A7094C`), both holding 110 entries of which 90 carry
   references. `evaluation/rrf_sweep.py:18` reads `data/qrels.json` while
   `evaluation/ablation_rankers.py:251` uses `qrels_expanded.json` as the
   expanded-corpus qrels, so the two evaluation paths consume the same file
   under different names. The "expanded" qrels are not a distinct set, and the
   small-corpus path is not using a separate file either.

---

## 8. Reproduction

```powershell
# Fix verification (no embedding, seconds)
.\venv\Scripts\python.exe evaluation\dryrun_decade_allocation.py

# Ranker metrics on n=90 and n=88
.\venv\Scripts\python.exe evaluation\measure_qrel_exclusion.py

# Whether rankers are behaviourally distinct
.\venv\Scripts\python.exe evaluation\check_ranker_distinctness.py
```

`measure_qrel_exclusion.py` writes `evaluation/qrel_exclusion_impact.json`.

**Note on source-dataset inspection:** per-decade source counts were obtained by
streaming the `publication_date` column from
`Bhawna/ChroniclingAmericaQA` (`datasets.load_dataset(..., streaming=True)`).
Parquet is columnar, so this pulls a few MB rather than the full 1.4 GB export.
