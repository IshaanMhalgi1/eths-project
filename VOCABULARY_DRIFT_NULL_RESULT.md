# Vocabulary Drift Experiment — Null Result

**Conclusion**: No evidence of vocabulary drift effect. Apparent cross-decade differences are mechanical artifacts of qrels construction and pool-size restriction.

## What the data shows

| Query Decade | Qrels Alignment | Same-Decade R@10 | Full-Corpus R@10 | Δ | Explanation |
|--------------|-----------------|------------------|------------------|---|-------------|
| 1800s        | 10/12 match     | 0.200            | 0.267            | +0.067 | 2 misaligned queries (q14 "after 1805", q15 "since 1802") have relevant docs in 1820s/1850s/1860s; full-corpus finds them, same-decade excludes them |
| 1810s        | 7/8 match       | 0.150            | 0.075            | -0.075 | Pool-size reduction helps when relevant docs are in-query-decade |
| 1820s        | 9/9 match       | 0.022            | 0.000            | -0.022 | Pool-size reduction; both near zero (thin slice, 9 queries) |
| 1830s        | 10/10 match     | 0.320            | 0.260            | -0.060 | Pool-size reduction |
| 1840s        | 9/9 match       | 0.222            | 0.156            | -0.067 | Pool-size reduction |
| 1850s        | 9/9 match       | 0.289            | 0.222            | -0.067 | Pool-size reduction |
| 1860s        | 11/11 match     | 0.455            | 0.382            | -0.073 | Pool-size reduction |

## Key evidence

**Table 2 (specific decade-pair)**: Near-total zeros for all cross-decade pairs. This is expected — when qrels are decade-aligned, restricting to any *other* single decade excludes all relevant documents.

**1800s deep dive**: For the 10 matched queries, BM25 finds relevant 1800s docs in both same-decade and full-corpus modes at similar rates. The 0.067 gap comes entirely from q14 and q15 where `TemporalParser` extracted imprecise years ("after 1805" → start_year=1805, "since 1802" → start_year=1802), but the **term-overlap qrels builder found better lexical matches in later decades**.

**Direct document inspection confirms the mechanism**:

| Query | Parser start_year | Relevant Doc IDs (qrels) | Doc Years | Why Later Decade? |
|-------|-------------------|-------------------------|-----------|-------------------|
| q14: "shipping port arrivals after 1805" | 1806 | train_11751, train_11752 | 1821 | "after confession" → lexical match to "after" |
| | | train_92710 | 1856 | Actual port arrivals list (topical but wrong decade) |
| | | train_2213, train_2214 | 1806 | "vessel of state" → spurious match |
| q15: "medicines apothecary bitters since 1802" | 1803 | train_11844 | 1822 | "Heaton's Itch Ointment" ad |
| | | train_70102, train_70100 | 1850 | Medical ads |
| | | train_137143, train_137142 | 1869 | Legal/insurance text (spurious) |

All 8 relevant docs for these 2 queries fall in 1820s/1850s/1860s — the "after"/"since" temporal markers cause term-overlap to prefer documents using those same markers in later periods.

## Why this is not vocabulary drift

Vocabulary drift would predict: queries from decade D retrieve relevant docs from decade D' ≠ D better than from D, because language changed. Instead we observe:
- When qrels align with query decade → same-decade wins (mechanical pool reduction)
- When qrels misalign → full-corpus wins (mechanical access to actual relevant docs)
- No query decade shows better cross-decade retrieval to a *specific* other decade

The cross-decade retrieval that exists (Table 2 non-zeros: 1800s→1820s, 1800s→1850s, 1800s→1860s, 1810s→1820s) reflects qrels misalignment for temporal queries, not systematic vocabulary shift.

## Recommendation

Do not claim vocabulary drift effect. The experiment design conflates:
1. Temporal parser imprecision for "before/after/since" queries
2. Term-overlap qrels finding lexical matches in wrong decades
3. Pool-size mechanics of decade restriction

To genuinely test vocabulary drift, would need:
- Human-annotated qrels with known temporal relevance (not term-overlap)
- Queries without explicit temporal markers
- Evaluation of whether *semantically equivalent* queries across decades retrieve different document sets

**Status**: Experiment complete, null result documented. Not included in temporal-reranking report.