#!/usr/bin/env python
"""
Build candidate pools for human annotation v3.
- 23 queries implemented (22 in analysis after q21 calibration-only exclusion)
- For each query, union of top-20 from BM25, Dense, Hybrid (expanded corpus)
- Deduplicated using canonical mapping
- Output: annotation-ready JSON with document text, metadata, and empty relevance fields
- Date-hidden default per ANNOTATOR_GUIDELINES_V3.md
- NOTE: This implementation deviates from DOUBLE_ANNOTATION_PREP.md in 3 ways
  (see §0 of that document): (1) q21 was included despite being calibration-only,
  (2) no date-trap augmentation was performed, (3) the 5 "no-date control" queries
  are all explicit_year, not none.
"""
import os
import sys
import json
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from retrieval.bm25 import search_bm25, DEFAULT_INDEX
from retrieval.dense import search_dense
from retrieval.hybrid import search_hybrid
from api.canonical_docs import get_canonical

# 23 queries for v3 double-annotation (22 analyzed; q21 excluded as calibration-only).
# Actual query set deviates from DOUBLE_ANNOTATION_PREP.md — see §0 of that document.
# Breakdown by temporal_type (actual):
#   none: q1, q25 (2)
#   explicit_year: q5, q6, q13, q15, q17, q21(excl), q22, q34, q35, q36, q43, q56, q57, q63, q67, q73, q75, q76, q79 (19, 18 analyzed)
#   range: q9, q11 (2)
#   before_after: q13, q15 (counted above)
#   period: q17 (counted above)
# Note: "no-date control" queries q67, q73, q75, q76, q79 are actually explicit_year,
#   not genuine none-type controls. See §0.4 of DOUBLE_ANNOTATION_PREP.md.
SELECTED_QUERIES = [
    # Core (10) - re-annotate under v3 guidelines
    {"query_id": "q1", "query_text": "strayed horse reward advertisement", "temporal_type": "none", "corpus": "expanded"},
    {"query_id": "q5", "query_text": "obituaries deaths 1806", "temporal_type": "explicit_year", "corpus": "expanded"},
    {"query_id": "q6", "query_text": "real estate land for sale 1807", "temporal_type": "explicit_year", "corpus": "expanded"},
    {"query_id": "q9", "query_text": "political news congress 1800 to 1805", "temporal_type": "range", "corpus": "expanded"},
    {"query_id": "q11", "query_text": "legal public notice sheriff 1800 1810", "temporal_type": "range", "corpus": "expanded"},
    {"query_id": "q13", "query_text": "news dispatches France Europe before 1808", "temporal_type": "before_after", "corpus": "expanded"},
    {"query_id": "q15", "query_text": "medicines apothecary bitters since 1802", "temporal_type": "before_after", "corpus": "expanded"},
    {"query_id": "q17", "query_text": "European war news Jeffersonian Era", "temporal_type": "period", "corpus": "expanded"},
    {"query_id": "q21", "query_text": "War of 1812 navy battles", "temporal_type": "explicit_year", "corpus": "expanded"},
    {"query_id": "q22", "query_text": "British blockade American ports 1813", "temporal_type": "explicit_year", "corpus": "expanded"},
    
    # Re-adjudication (2)
    {"query_id": "q25", "query_text": "Era of Good Feelings Monroe presidency", "temporal_type": "none", "corpus": "expanded"},
    {"query_id": "q57", "query_text": "Manifest Destiny Polk expansion 1845", "temporal_type": "explicit_year", "corpus": "expanded"},
    
    # Date-trap (6) - test period-conformance leakage
    {"query_id": "q34", "query_text": "railroad construction Baltimore Ohio 1828", "temporal_type": "explicit_year", "corpus": "expanded"},
    {"query_id": "q35", "query_text": "tariff abominations nullification crisis 1828", "temporal_type": "explicit_year", "corpus": "expanded"},
    {"query_id": "q36", "query_text": "temperance movement societies 1826", "temporal_type": "explicit_year", "corpus": "expanded"},
    {"query_id": "q43", "query_text": "abolitionist movement Liberator Garrison 1831", "temporal_type": "explicit_year", "corpus": "expanded"},
    {"query_id": "q56", "query_text": "telegraph lines expansion 1844", "temporal_type": "explicit_year", "corpus": "expanded"},
    {"query_id": "q63", "query_text": "Dred Scott decision Supreme Court 1857", "temporal_type": "explicit_year", "corpus": "expanded"},
    
    # No-date control (5) - no year strings in chunk text
    {"query_id": "q67", "query_text": "Know Nothing party nativism 1855", "temporal_type": "explicit_year", "corpus": "expanded"},
    {"query_id": "q73", "query_text": "Gettysburg battle casualties 1863", "temporal_type": "explicit_year", "corpus": "expanded"},
    {"query_id": "q75", "query_text": "Lincoln assassination 1865", "temporal_type": "explicit_year", "corpus": "expanded"},
    {"query_id": "q76", "query_text": "Reconstruction acts Congress 1867", "temporal_type": "explicit_year", "corpus": "expanded"},
    {"query_id": "q79", "query_text": "Morrill Land Grant colleges 1862", "temporal_type": "explicit_year", "corpus": "expanded"},
]

TOP_K = 20

# (query_id, canonical_parent_doc_id) -> {retriever: score}
_SCORE_MAP = {}

def search_all(query_text, index_name, top_k=TOP_K):
    """Get top-K from BM25, Dense, Hybrid."""
    bm25_results = search_bm25(query_text, size=top_k, index_name=index_name)
    dense_results = search_dense(query_text, size=top_k, index_name=index_name)
    # alpha=1.0 for expanded corpus (per RRF sweep results)
    hybrid_results = search_hybrid(query_text, size=top_k, alpha=1.0, index_name=index_name)
    return bm25_results, dense_results, hybrid_results

def deduplicate_candidates(all_results):
    """Deduplicate by canonical parent_doc_id (union of retriever top-K)."""
    seen = {}
    for r in all_results:
        canonical_pid = get_canonical(r['parent_doc_id'])
        if canonical_pid not in seen:
            r['canonical_parent_doc_id'] = canonical_pid
            seen[canonical_pid] = r
        else:
            if r['score'] > seen[canonical_pid]['score']:
                r['canonical_parent_doc_id'] = canonical_pid
                seen[canonical_pid] = r
    return list(seen.values())

def build_annotation_pool(query_info):
    """Build candidate pool for one query."""
    index_name = DEFAULT_INDEX
    bm25, dense, hybrid = search_all(query_info['query_text'], index_name)
    
    # UNION of each retriever's top-K, then dedup
    all_results = bm25 + dense + hybrid
    deduped = deduplicate_candidates(all_results)
    
    # Deterministic display order (round-robin across retrievers)
    sources = [bm25, dense, hybrid]
    queues = [[r['parent_doc_id'] for r in src] for src in sources]
    cursors = [0, 0, 0]
    order, emitted = [], set()
    while len(order) < len(deduped):
        progressed = False
        for si in range(3):
            while cursors[si] < len(queues[si]):
                cpid = get_canonical(queues[si][cursors[si]])
                cursors[si] += 1
                if cpid not in emitted:
                    emitted.add(cpid)
                    order.append(cpid)
                    progressed = True
                    break
        if not progressed:
            break
    by_canon = {get_canonical(r['parent_doc_id']): r for r in deduped}
    deduped = [by_canon[c] for c in order if c in by_canon]
    
    # Format for annotation
    candidates = []
    for i, r in enumerate(deduped):
        _SCORE_MAP[(query_info['query_id'], r['canonical_parent_doc_id'])] = {
            "bm25": next((x['score'] for x in bm25 if get_canonical(x['parent_doc_id']) == r['canonical_parent_doc_id']), None),
            "dense": next((x['score'] for x in dense if get_canonical(x['parent_doc_id']) == r['canonical_parent_doc_id']), None),
            "hybrid": next((x['score'] for x in hybrid if get_canonical(x['parent_doc_id']) == r['canonical_parent_doc_id']), None),
        }
        candidates.append({
            "candidate_id": f"{query_info['query_id']}_cand_{i}",
            "canonical_parent_doc_id": r['canonical_parent_doc_id'],
            "original_parent_doc_id": r['parent_doc_id'],
            "chunk_id": r['chunk_id'],
            "text": r['text'],
            "metadata": {
                "publication_year": r.get('publication_year'),
                "historical_start": r.get('historical_start'),
                "historical_end": r.get('historical_end'),
                "historical_period": r.get('historical_period'),
                "location": r.get('location')
            },
            "relevance_annotator1": None,
            "relevance_annotator2": None,
            "relevance_final": None,
            "notes_annotator1": "",
            "notes_annotator2": ""
        })
    
    return {
        "query_id": query_info['query_id'],
        "query_text": query_info['query_text'],
        "temporal_type": query_info['temporal_type'],
        "corpus": query_info['corpus'],
        "num_candidates": len(candidates),
        "candidates": candidates
    }

def main():
    print("Building v3 candidate pools for human annotation...")
    print(f"Selected queries: {len(SELECTED_QUERIES)}")
    
    pools = []
    for q in SELECTED_QUERIES:
        print(f"  Processing {q['query_id']}: {q['query_text']} [{q['corpus']}]")
        pool = build_annotation_pool(q)
        pools.append(pool)
        print(f"    -> {pool['num_candidates']} unique candidates (after dedup)")
    
    # Save annotation pools (score-free, for annotators)
    output = {
        "version": "3.0",
        "description": "Human annotation candidate pools for ETHS v3 double-annotation. 23 queries built (22 analyzed after excluding q21 calibration-only). 18 are explicit_year/period, 2 are range, 2 are none-type. Union of top-20 from BM25/Dense/Hybrid on expanded corpus (1800-1869), deduplicated via canonical mapping. No date-trap augmentation was performed (contrary to DOUBLE_ANNOTATION_PREP.md). Date-hidden default per ANNOTATOR_GUIDELINES_V3.md. See §0 of DOUBLE_ANNOTATION_PREP.md for protocol deviations.",
        "annotator_guidelines_ref": "ANNOTATOR_GUIDELINES_V3.md",
        "queries": pools
    }
    
    output_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'annotation_pools_v3.json')
    with open(output_path, 'w') as f:
        json.dump(output, f, indent=2)
    
    print(f"\nSaved v3 pools to {output_path}")
    
    # Post-hoc sidecar WITH retriever scores (NOT for annotators)
    scored = {
        "version": "3.0-scored",
        "_warning": "CONTAINS RETRIEVER SCORES. Do not give this file to annotators.",
        "queries": []
    }
    for pool in pools:
        scored["queries"].append({
            "query_id": pool['query_id'],
            "query_text": pool['query_text'],
            "candidates": [
                {"canonical_parent_doc_id": c['canonical_parent_doc_id']}
                for c in pool['candidates']
            ]
        })
    for pool, sp in zip(pools, scored["queries"]):
        for c, sc in zip(pool['candidates'], sp["candidates"]):
            sc["retriever_scores"] = _SCORE_MAP.get(
                (pool['query_id'], c['canonical_parent_doc_id']))
    
    scored_path = os.path.join(os.path.dirname(__file__), '..', 'data',
                               'annotation_pools_v3_with_scores.json')
    with open(scored_path, 'w') as f:
        json.dump(scored, f, indent=2)
    print(f"Scored sidecar (NOT for annotators) saved to {scored_path}")
    
    # Copy to annotation package for UI
    annotation_package_dir = os.path.join(os.path.dirname(__file__), '..', 'annotation_package', 'data', 'annotation')
    os.makedirs(annotation_package_dir, exist_ok=True)
    
    package_path = os.path.join(annotation_package_dir, 'annotation_pools.json')
    with open(package_path, 'w') as f:
        json.dump(output, f, indent=2)
    print(f"Copied to annotation package: {package_path}")

if __name__ == '__main__':
    main()