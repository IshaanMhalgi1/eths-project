# Vocabulary Drift Experiment — Design Document

## Objective

Test whether query vocabulary from one decade retrieves well against documents from a different decade on the 1800–1900 corpus, measuring the effect of historical language change on retrieval performance.

## Hypothesis

Historical language change (vocabulary drift) degrades cross-decade retrieval:
- Same-decade queries → documents: Higher recall/MRR
- Cross-decade queries → documents: Lower recall/MRR
- Drift magnitude increases with temporal distance

## Experimental Design

### Corpus
- **Expanded corpus**: 50,000 chunks, 1800–1900, stratified by decade
- **Queries**: 90 queries from `qrels.json`, grouped by temporal intent (start_year)
- **Decades with queries**: 1780s (2), 1800s (12), 1810s (8), 1820s (9), 1830s (10), 1840s (9), 1850s (9), 1860s (11)

### Methods Tested
1. **BM25** (lexical) — most sensitive to vocabulary drift
2. **Dense** (semantic) — expected to be more robust to drift
3. **Hybrid** (RRF α=0.5) — intermediate

### Evaluation Protocol

For each query decade D_q and target document decade D_d:

```
Recall@10(D_q → D_d) = fraction of query's relevant docs found in top-10 from decade D_d
MRR(D_q → D_d) = mean reciprocal rank of first relevant doc from decade D_d
```

**Conditions:**
- **Same-decade**: D_q = D_d (control)
- **Cross-decade**: D_q ≠ D_d (treatment)
- **Full-corpus**: No decade filter (baseline)

### Metrics
- Δ Recall@10 = Recall(same-decade) - Recall(cross-decade)
- Δ MRR = MRR(same-decade) - MRR(cross-decade)
- Drift curve: Δ vs |D_q - D_d| (temporal distance)

## Implementation

Script: `evaluation/vocabulary_drift.py`

```python
def evaluate_on_corpus_subset(query_text, true_docs, target_decade=None, method='bm25'):
    # Retrieve with method
    # Filter results by target_decade if specified
    # Deduplicate by parent_doc_id
    # Compute Recall@10, MRR
```

### Experiment Matrix

| Query Decade | Target Decades | Methods |
|--------------|----------------|---------|
| 1800s (12)   | 1800s–1860s    | BM25, Dense, Hybrid |
| 1810s (8)    | 1800s–1860s    | BM25, Dense, Hybrid |
| 1820s (9)    | 1800s–1860s    | BM25, Dense, Hybrid |
| 1830s (10)   | 1800s–1860s    | BM25, Dense, Hybrid |
| 1840s (9)    | 1800s–1860s    | BM25, Dense, Hybrid |
| 1850s (9)    | 1800s–1860s    | BM25, Dense, Hybrid |
| 1860s (11)   | 1800s–1860s    | BM25, Dense, Hybrid |

Total: ~68 query/decade/method combinations per method.

## Expected Outcomes

1. **BM25**: Largest drift (lexical mismatch)
2. **Dense**: Smallest drift (semantic similarity)
3. **Hybrid**: Intermediate
4. **Drift increases with |Δdecade|**: 1800s→1860s > 1800s→1810s

## Prerequisites

- OpenSearch running on localhost:9200
- Expanded corpus indexed (50,000 chunks)
- qrels.json with 90 queries

## Execution

```bash
cd eths
.\venv\Scripts\python.exe evaluation/vocabulary_drift.py
```

## Output Format

```
--- Method: BM25 ---
  Query decade: 1800s (12 queries)
    Same-decade:  Recall@10=0.XXX, MRR=0.XXX
    Cross-decade: Recall@10=0.XXX, MRR=0.XXX
    1800s→1810s:  Recall@10=0.XXX, MRR=0.XXX
    1800s→1820s:  Recall@10=0.XXX, MRR=0.XXX
    ...

DRIFT SUMMARY:
  1800s: Same=0.XXX, Full=0.XXX, Δ=-0.XXX
  1810s: Same=0.XXX, Full=0.XXX, Δ=-0.XXX
  ...
```

## Statistical Validation

- Bootstrap 95% CIs on Δ Recall@10 per decade pair
- Significance: CI doesn't include 0
- Effect size reporting: Cohen's d for same vs cross

## Connection to Temporal Reranking Finding

This experiment directly tests the mechanism behind the corpus-span finding:
- If vocabulary drift is real, cross-decade retrieval degrades
- Temporal reranking on 100-year corpus may partially compensate by down-weighting chronologically mismatched docs
- On 10-year corpus, drift is negligible → temporal reranking adds noise

---

**Status**: Script written (`evaluation/vocabulary_drift.py`), awaiting OpenSearch to run.