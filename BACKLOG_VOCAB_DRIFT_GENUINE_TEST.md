# Backlog Item: Genuine Vocabulary Drift Test

**Status**: Proposed follow-up (not yet started)
**Priority**: Medium — scientific completeness
**Depends on**: Human annotation budget / qrels redesign

## Problem
The current vocabulary drift experiment (null result) conflates:
1. Temporal parser imprecision for "before/after/since" queries
2. Term-overlap qrels finding lexical matches in wrong decades
3. Pool-size mechanics of decade restriction

No genuine vocabulary drift signal was detected because the qrels construction method (term-overlap) is itself lexically biased and temporally imprecise.

## Proper Experimental Design

### 1. Human-annotated temporal qrels
- Annotators judge relevance for queries **without explicit temporal markers**
- Example queries: "wheat prices", "court proceedings", "ship arrivals", "marriage announcements"
- Annotators label relevant docs with their *true* temporal relevance (not lexical match)
- This isolates vocabulary change from temporal parsing artifacts

### 2. Temporal-marker-free query set
- Curate queries that don't contain "1805", "after 1800", "since 1820", etc.
- Use general historical concepts: "harvest failure", "epidemic response", "legislative debate", "frontier settlement"
- Ensures temporal intent comes from query semantics, not explicit years

### 3. Cross-decade semantic equivalence test
- For each query, create semantically equivalent versions using decade-appropriate terminology
- Example: 1800s "fever and ague" vs 1850s "malaria and chills" vs 1880s "malarial fever"
- Test whether each version retrieves docs from its own decade better than others

### 4. Evaluation metrics
- Compare same-decade vs cross-decade retrieval **with human qrels** (not term-overlap)
- Measure whether embedding models (dense retrieval) outperform BM25 on cross-decade semantic matches
- Bootstrap CIs for all comparisons

### 5. Corpus spans
- Test on both 1800–1810 (small, ~2K chunks) and 1800–1900 (expanded, ~50K chunks)
- Controls for corpus size effects

## Resources Needed
- ~200 human relevance judgments (10 queries × 20 docs each, 2 annotators)
- Annotator guidelines for historical document relevance
- ~2-3 hours annotation time per annotator

## Expected Outcome
- If vocabulary drift exists: dense retrieval should outperform BM25 on cross-decade semantic matches; same-decade lexical queries should underperform cross-decade semantic queries
- If no drift: BM25 and dense should behave similarly across decades when qrels are semantically annotated

## Related Work
- Prior ETHS temporal reranking finding (validated): β=0.5 helps on 100-yr corpus (MRR 0.387 vs 0.204, p<0.05)
- Current null result: vocabulary_drift experiment measured qrels construction artifacts, not drift

## Tracking
- Created: 2026-09-13
- Blocked on: Annotation budget / qrels redesign decision
- Owner: TBD