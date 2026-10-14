"""
Agreement-only qrels variants, per-query disagreement analysis,
Stuart-Maxwell marginal homogeneity test, and PABAK for v3 annotations.
"""
import json
import os
import sys
import numpy as np
from collections import defaultdict

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIT = os.path.join(REPO, 'data', 'qrels_human_annotated_v2_audit.json')
FINAL_QRELS = os.path.join(REPO, 'data', 'qrels_human_annotated_v2.json')
DATA = os.path.join(REPO, 'data')

def cohen_kappa(pairs):
    n = len(pairs)
    if n == 0:
        return None
    cm = np.zeros((3, 3), dtype=int)
    for a, b in pairs:
        cm[a, b] += 1
    po = cm.trace() / n
    ra = cm.sum(axis=1) / n
    ca = cm.sum(axis=0) / n
    pe = (ra * ca).sum()
    if pe >= 1:
        return 1.0
    return (po - pe) / (1 - pe)

def weighted_kappa_linear(pairs):
    n = len(pairs)
    if n == 0:
        return None
    cm = np.zeros((3, 3), dtype=int)
    for a, b in pairs:
        cm[a, b] += 1
    weights = np.array([[0, 1, 2], [1, 0, 1], [2, 1, 0]], dtype=float)
    agree_w = 1 - weights / 2
    po_w = (cm * agree_w).sum() / n
    ra = cm.sum(axis=1) / n
    ca = cm.sum(axis=0) / n
    exp = np.outer(ra, ca)
    pe_w = (exp * agree_w).sum()
    if pe_w >= 1:
        return 1.0
    return (po_w - pe_w) / (1 - pe_w)

def pabak(pairs):
    """Prevalence-and-bias-adjusted kappa (3x3)."""
    n = len(pairs)
    if n == 0:
        return None
    cm = np.zeros((3, 3), dtype=int)
    for a, b in pairs:
        cm[a, b] += 1
    po = cm.trace() / n
    # PABAK = (po - 1/k) / (1 - 1/k) for k categories
    # Standard PABAK formula for 3 categories:
    k = 3
    p_ab = (k * po - 1) / (k - 1)
    if p_ab > 1.0:
        p_ab = 1.0
    if p_ab < -1.0:
        p_ab = -1.0
    return p_ab

def stuart_maxwell_test(cm):
    """Stuart-Maxwell test for marginal homogeneity on a k x k table.
    Returns chi2 statistic, df, p-value.
    """
    from scipy import stats
    k = cm.shape[0]
    n = cm.sum()
    row_sums = cm.sum(axis=1)
    col_sums = cm.sum(axis=0)
    
    # Marginal differences d_i = n_{i.} - n_{.i} (drop last category)
    d = (row_sums - col_sums)[:-1].astype(float)
    
    # Covariance matrix S (counts, not proportions)
    # S_{ij} = δ_{ij}*(n_{i.} + n_{.i}) - (n_{ij} + n_{ji})
    # Drop last row/col due to singularity
    size = k - 1
    S = np.zeros((size, size))
    for i in range(size):
        for j in range(size):
            if i == j:
                S[i, j] = row_sums[i] + col_sums[i] - 2 * cm[i, i]
            else:
                S[i, j] = -(cm[i, j] + cm[j, i])
    
    # chi2 = d' S^{-1} d  (using counts throughout)
    S_inv = np.linalg.inv(S)
    chi2 = float(d @ S_inv @ d)
    df = k - 1
    p = float(1 - stats.chi2.cdf(chi2, df))
    return chi2, df, p

def main():
    audit = json.load(open(AUDIT, encoding='utf-8'))
    J = audit['judgments']
    
    # Load query metadata from final qrels
    final = json.load(open(FINAL_QRELS, encoding='utf-8'))
    query_meta = {q['query_id']: q for q in final['queries']}
    query_text_map = {qid: q['query_text'] for qid, q in query_meta.items()}
    
    # Group by query
    by_query = defaultdict(list)
    for j in J:
        by_query[j['query_id']].append(j)
    
    all_pairs = [(j['a1'], j['a2']) for j in J]
    
    # Confusion matrix
    cm = np.zeros((3, 3), dtype=int)
    for a, b in all_pairs:
        cm[a, b] += 1
    
    k_unw = cohen_kappa(all_pairs)
    k_w = weighted_kappa_linear(all_pairs)
    k_pabak = pabak(all_pairs)
    
    print("=" * 70)
    print("UPDATED AGREEMENT ANALYSIS FOR v3 ANNOTATIONS")
    print("=" * 70)
    print(f"Total judgments: {len(all_pairs)}")
    print(f"Unweighted kappa: {k_unw:.4f}")
    print(f"Weighted (linear) kappa: {k_w:.4f}")
    print(f"PABAK: {k_pabak:.4f}")
    print(f"\nConfusion matrix (A1 rows, A2 cols):\n{cm}")
    
    # Stuart-Maxwell test
    chi2_sm, df_sm, p_sm = stuart_maxwell_test(cm)
    print(f"\nStuart-Maxwell test for marginal homogeneity:")
    print(f"  chi2 = {chi2_sm:.4f}, df = {df_sm}, p = {p_sm:.6f}")
    row_sums = cm.sum(axis=1)
    col_sums = cm.sum(axis=0)
    print(f"  Row marginals (A1): {row_sums.tolist()}")
    print(f"  Col marginals (A2): {col_sums.tolist()}")
    print(f"  Marginal diff (A1-A2): {(row_sums - col_sums).tolist()}")
    
    # Agreement-only analysis
    print("\n" + "=" * 70)
    print("AGREEMENT-ONLY ANALYSIS")
    print("=" * 70)
    
    # Strict agreement: a1 == a2
    strict_pairs = [(a, b) for a, b in all_pairs if a == b]
    strict_count = len(strict_pairs)
    
    # Adjacent agreement: |a1 - a2| <= 1
    adjacent_pairs = [(a, b) for a, b in all_pairs if abs(a - b) <= 1]
    adjacent_count = len(adjacent_pairs)
    
    # 0-vs-2 flat disagreement (maximal disagreement)
    flat_disagree = [(a, b) for a, b in all_pairs if abs(a - b) == 2]
    flat_count = len(flat_disagree)
    
    print(f"Total judgments: {len(all_pairs)}")
    print(f"Strict agreement (a1==a2): {strict_count} ({100*strict_count/len(all_pairs):.1f}%)")
    print(f"Adjacent agreement (|a1-a2|<=1): {adjacent_count} ({100*adjacent_count/len(all_pairs):.1f}%)")
    print(f"Flat disagreement (|a1-a2|==2): {flat_count} ({100*flat_count/len(all_pairs):.1f}%)")
    
    # Per-query 0-vs-2 flat disagreements
    print("\n" + "-" * 70)
    print("PER-QUERY 0-vs-2 FLAT DISAGREEMENTS (maximal disagreement)")
    print("-" * 70)
    print(f"{'Query':>6} {'Text (abbrev)':<40} {'0vs2':>4} {'Total':>5}  %")
    
    for qid in sorted(by_query.keys()):
        pairs_q = [(j['a1'], j['a2']) for j in by_query[qid]]
        n_q = len(pairs_q)
        n_flat = sum(1 for a, b in pairs_q if abs(a - b) == 2)
        n_agree = sum(1 for a, b in pairs_q if a == b)
        text = query_text_map.get(qid, 'unknown')[:40]
        pct = 100 * n_flat / n_q if n_q > 0 else 0
        agree_pct = 100 * n_agree / n_q if n_q > 0 else 0
        print(f"{qid:>6} {text:<40} {n_flat:>4} {n_q:>5}  {pct:.0f}%  (agree: {agree_pct:.0f}%)")
    
    
    # Build agreement-only qrels variants
    
    # Build strict agreement qrels
    strict_relevant = defaultdict(list)
    for j in J:
        if j['a1'] == j['a2'] and j['a1'] >= 1:
            strict_relevant[j['query_id']].append(j['doc_id'])
    
    strict_qrels = {
        '_schema_note': 'Human-annotated qrels (strict agreement only). Only judgments where both annotators assigned the same label (>=1) are included as relevant. Disagreements excluded entirely — conservative, high-precision ground truth.',
        'resolution_method': 'STRICT AGREEMENT (a1==a2 AND label>=1)',
        'n_queries': len(strict_relevant),
        'n_relevant_docs': sum(len(v) for v in strict_relevant.values()),
        'n_judgments_surviving': strict_count,
        'n_judgments_total': len(all_pairs),
        'percent_agreement': round(100 * strict_count / len(all_pairs), 1),
        'cohen_kappa': round(k_unw, 3) if k_unw else None,
        'queries': [
            {
                'query_id': qid,
                'query_text': query_meta[qid]['query_text'],
                'temporal_type': query_meta[qid]['temporal_type'],
                'corpus': query_meta[qid]['corpus'],
                'relevant_doc_ids': sorted(docs),
            }
            for qid, docs in sorted(strict_relevant.items())
        ],
    }
    
    strict_path = os.path.join(DATA, 'qrels_human_annotated_v3_agree_strict.json')
    with open(strict_path, 'w', encoding='utf-8') as f:
        json.dump(strict_qrels, f, indent=2)
    print(f"Strict agreement qrels: {strict_count}/{len(all_pairs)} judgments "
          f"({100*strict_count/len(all_pairs):.1f}%) survive")
    print(f"  -> {sum(len(v) for v in strict_relevant.values())} relevant docs across "
          f"{len(strict_relevant)} queries")
    print(f"  Saved to {strict_path}")
    
    # Build adjacent agreement qrels (both agree OR differ by 1, then use higher score)
    adjacent_relevant = defaultdict(list)
    for j in J:
        if abs(j['a1'] - j['a2']) <= 1:
            # Use max of the two (slightly generous toward relevance)
            max_score = max(j['a1'], j['a2'])
            if max_score >= 1:
                adjacent_relevant[j['query_id']].append(j['doc_id'])
    
    adjacent_qrels = {
        '_schema_note': 'Human-annotated qrels (adjacent agreement). Judgments where |a1-a2|<=1 are included (both agree OR adjacent disagreement). Score = max(a1,a2). Excludes only 0-vs-2 maximal disagreements.',
        'resolution_method': 'ADJACENT AGREEMENT (|a1-a2|<=1), score=max(a1,a2), threshold>=1',
        'n_queries': len(adjacent_relevant),
        'n_relevant_docs': sum(len(v) for v in adjacent_relevant.values()),
        'n_judgments_surviving': adjacent_count,
        'n_judgments_total': len(all_pairs),
        'percent_agreement': round(100 * adjacent_count / len(all_pairs), 1),
        'maximal_disagreements_excluded': flat_count,
        'cohen_kappa': round(k_unw, 3) if k_unw else None,
        'queries': [
            {
                'query_id': qid,
                'query_text': query_meta[qid]['query_text'],
                'temporal_type': query_meta[qid]['temporal_type'],
                'corpus': query_meta[qid]['corpus'],
                'relevant_doc_ids': sorted(docs),
            }
            for qid, docs in sorted(adjacent_relevant.items())
        ],
    }
    
    adjacent_path = os.path.join(DATA, 'qrels_human_annotated_v3_agree_adjacent.json')
    with open(adjacent_path, 'w', encoding='utf-8') as f:
        json.dump(adjacent_qrels, f, indent=2)
    print(f"\nAdjacent agreement qrels: {adjacent_count}/{len(all_pairs)} judgments "
          f"({100*adjacent_count/len(all_pairs):.1f}%) survive")
    print(f"  -> {sum(len(v) for v in adjacent_relevant.values())} relevant docs across "
          f"{len(adjacent_relevant)} queries")
    print(f"  Excluded: {flat_count} maximal disagreements (0-vs-2)")
    print(f"  Saved to {adjacent_path}")

if __name__ == '__main__':
    main()