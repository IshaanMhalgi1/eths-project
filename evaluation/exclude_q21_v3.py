"""
Exclude q21 from all v3 analysis and recompute metrics.
Reports old (with q21) vs new (without q21) values side by side.
Updates: qrels_human_annotated_v2.json, agreement-only variants, audit file.
"""
import json
import os
import sys
import numpy as np

sys.stdout.reconfigure(encoding='utf-8')

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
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
    n = len(pairs)
    if n == 0:
        return None
    cm = np.zeros((3, 3), dtype=int)
    for a, b in pairs:
        cm[a, b] += 1
    po = cm.trace() / n
    k = 3
    p_ab = (k * po - 1) / (k - 1)
    if p_ab > 1.0:
        p_ab = 1.0
    if p_ab < -1.0:
        p_ab = -1.0
    return p_ab

def stuart_maxwell_test(cm):
    from scipy import stats
    k = cm.shape[0]
    n = cm.sum()
    row_sums = cm.sum(axis=1)
    col_sums = cm.sum(axis=0)
    d = (row_sums - col_sums)[:-1].astype(float)
    size = k - 1
    A = np.zeros((size, size))
    for i in range(size):
        for j in range(size):
            if i == j:
                A[i, j] = (row_sums[i] + col_sums[i] - 2 * cm[i, i]) / n
            else:
                A[i, j] = -(cm[i, j] + cm[j, i]) / n
    A_inv = np.linalg.inv(A)
    d_prop = d / n  # marginal proportions
    chi2 = float(d_prop @ A_inv @ d_prop * n)  # scale back
    df = k - 1
    p = float(1 - stats.chi2.cdf(chi2, df))
    return chi2, df, p

def main():
    # Load original audit (with q21)
    audit_path = os.path.join(DATA, 'qrels_human_annotated_v2_audit.json')
    audit = json.load(open(audit_path, encoding='utf-8'))
    J = audit['judgments']
    
    # Original pairs (all 23, 507 judgments)
    all_pairs_orig = [(j['a1'], j['a2']) for j in J]
    
    # Filtered pairs (exclude q21, 490 judgments)
    all_pairs_noq21 = [(j['a1'], j['a2']) for j in J if j['query_id'] != 'q21']
    
    # Confusion matrices
    cm_orig = np.zeros((3, 3), dtype=int)
    cm_noq21 = np.zeros((3, 3), dtype=int)
    for a, b in all_pairs_orig:
        cm_orig[a, b] += 1
    for a, b in all_pairs_noq21:
        cm_noq21[a, b] += 1
    
    k_unw_orig = cohen_kappa(all_pairs_orig)
    k_w_orig = weighted_kappa_linear(all_pairs_orig)
    k_pabak_orig = pabak(all_pairs_orig)
    chi2_orig, df_orig, p_orig = stuart_maxwell_test(cm_orig)
    
    k_unw_new = cohen_kappa(all_pairs_noq21)
    k_w_new = weighted_kappa_linear(all_pairs_noq21)
    k_pabak_new = pabak(all_pairs_noq21)
    chi2_new, df_new, p_new = stuart_maxwell_test(cm_noq21)
    
    print("=" * 70)
    print("METRICS COMPARISON: WITH q21 vs WITHOUT q21")
    print("=" * 70)
    print(f"{'Metric':<35} {'With q21':>15} {'Without q21':>15} {'Delta':>10}")
    print("-" * 75)
    
    def fmt(v):
        return f"{v:.4f}" if v is not None else "n/a"
    
    print(f"{'Total judgments':<35} {len(all_pairs_orig):>15} {len(all_pairs_noq21):>15} {len(all_pairs_orig)-len(all_pairs_noq21):>10}")
    print(f"{'Unweighted kappa':<35} {fmt(k_unw_orig):>15} {fmt(k_unw_new):>15} {k_unw_new-k_unw_orig if k_unw_new and k_unw_orig else 'N/A':>10}")
    print(f"{'Weighted (linear) kappa':<35} {fmt(k_w_orig):>15} {fmt(k_w_new):>15} {k_w_new-k_w_orig if k_w_new and k_w_orig else 'N/A':>10}")
    print(f"{'PABAK':<35} {fmt(k_pabak_orig):>15} {fmt(k_pabak_new):>15} {k_pabak_new-k_pabak_orig if k_pabak_new and k_pabak_orig else 'N/A':>10}")
    print(f"{'Stuart-Maxwell chi2':<35} {chi2_orig:>15.4f} {chi2_new:>15.4f} {chi2_new-chi2_orig:>10.4f}")
    print(f"{'Stuart-Maxwell p':<35} {p_orig:>15.6f} {p_new:>15.6f} {p_new-p_orig:>10.6f}")
    
    print(f"\nConfusion matrix (WITH q21):\n{cm_orig}")
    print(f"Confusion matrix (WITHOUT q21):\n{cm_noq21}")
    
    print(f"\nMarginals (WITH q21)    A1={cm_orig.sum(axis=1).tolist()} A2={cm_orig.sum(axis=0).tolist()}")
    print(f"Marginals (WITHOUT q21) A1={cm_noq21.sum(axis=1).tolist()} A2={cm_noq21.sum(axis=0).tolist()}")
    
    # Per-query stats without q21
    by_query_noq21 = {}
    for j in J:
        if j['query_id'] != 'q21':
            by_query_noq21.setdefault(j['query_id'], []).append(j)
    
    per_q_weighted_new = {}
    for qid in sorted(by_query_noq21.keys()):
        pairs_q = [(j['a1'], j['a2']) for j in by_query_noq21[qid]]
        per_q_weighted_new[qid] = {
            'n': len(pairs_q),
            'weighted_kappa': weighted_kappa_linear(pairs_q),
            'unweighted_kappa': cohen_kappa(pairs_q),
        }
    
    # --- Update audit file ---
    old_q21_entry = per_q_weighted_new.get('q21', {})
    # The old audit has q21 entries; we need to remove them
    
    # Update annotation_history_audit_v3.json
    audit_v3_path = os.path.join(REPO, 'evaluation', 'annotation_history_audit_v3.json')
    audit_v3 = json.load(open(audit_v3_path, encoding='utf-8'))
    
    # Record with-q21 values
    audit_v3['q21_exclusion_note'] = {
        'excluded_query': 'q21',
        'reason': 'q21 was designated calibration-only in DOUBLE_ANNOTATION_PREP.md Step 0 but was included in the annotation pool (build_annotation_pools_v3.py line 32). Excluded from all analysis per protocol.',
        'n_judgments_excluded': len(all_pairs_orig) - len(all_pairs_noq21),
    }
    audit_v3['with_q21_metrics'] = {
        'n_judgments': len(all_pairs_orig),
        'cohen_kappa': float(k_unw_orig),
        'weighted_kappa_linear': float(k_w_orig),
        'pabak': float(k_pabak_orig),
        'stuart_maxwell_chi2': chi2_orig,
        'stuart_maxwell_df': df_orig,
        'stuart_maxwell_p': p_orig,
        'confusion_matrix': cm_orig.tolist(),
    }
    audit_v3['without_q21_metrics'] = {
        'n_judgment': len(all_pairs_noq21),
        'cohen_kappa': float(k_unw_new),
        'weighted_kappa_linear': float(k_w_new),
        'pabak': float(k_pabak_new),
        'stuart_maxwell_chi2': chi2_new,
        'stuart_maxwell_df': df_new,
        'stuart_maxwell_p': p_new,
        'confusion_matrix': cm_noq21.tolist(),
        'confusion_matrix_row_marginals': cm_noq21.sum(axis=1).tolist(),
        'confusion_matrix_col_marginals': cm_noq21.sum(axis=0).tolist(),
        'per_query_stats': per_q_weighted_new,
    }
    
    # Set primary metrics to without-q21 values
    audit_v3['n_queries'] = 22
    audit_v3['n_judgments'] = len(all_pairs_noq21)
    audit_v3['unweighted_kappa'] = {
        'point_estimate': float(k_unw_new),
        'method': 'without q21 (calibration query excluded)',
    }
    audit_v3['weighted_kappa_linear']['point_estimate'] = float(k_w_new)
    audit_v3['stuart_maxwell_test'] = {
        'point_estimate': float(chi2_new),
        'df': df_new,
        'p_value': p_new,
    }
    audit_v3['pabak'] = float(k_pabak_new)
    audit_v3['confusion_matrix']['matrix'] = cm_noq21.tolist()
    audit_v3['confusion_matrix']['row_marginals'] = cm_noq21.sum(axis=1).tolist()
    audit_v3['confusion_matrix']['col_marginals'] = cm_noq21.sum(axis=0).tolist()
    
    with open(audit_v3_path, 'w', encoding='utf-8') as f:
        json.dump(audit_v3, f, indent=2)
    print(f"\nUpdated {audit_v3_path}")
    
    # --- Update qrels_human_annotated_v2.json ---
    final_path = os.path.join(DATA, 'qrels_human_annotated_v2.json')
    final = json.load(open(final_path, encoding='utf-8'))
    
    # Remove q21 from queries
    final['queries'] = [q for q in final['queries'] if q['query_id'] != 'q21']
    final['n_queries'] = len(final['queries'])
    final['exclusion_note'] = {
        'excluded_query': 'q21',
        'reason': 'Calibration-only per DOUBLE_ANNOTATION_PREP.md; was erroneously included in annotation pool.',
    }
    
    with open(final_path, 'w', encoding='utf-8') as f:
        json.dump(final, f, indent=2)
    print(f"Updated {final_path} (removed q21)")
    
    # --- Update agreement-only variants ---
    for variant, fname in [('strict', 'qrels_human_annotated_v3_agree_strict.json'),
                            ('adjacent', 'qrels_human_annotated_v3_agree_adjacent.json')]:
        path = os.path.join(DATA, fname)
        data = json.load(open(path, encoding='utf-8'))
        
        # Remove q21 from queries
        data['queries'] = [q for q in data['queries'] if q['query_id'] != 'q21']
        data['n_queries'] = len(data['queries'])
        
        # Recount surviving judgments
        n_judgments_surviving = 0
        for j in J:
            if j['query_id'] != 'q21':
                if variant == 'strict' and j['a1'] == j['a2']:
                    n_judgments_surviving += 1
                elif variant == 'adjacent' and abs(j['a1'] - j['a2']) <= 1:
                    n_judgments_surviving += 1
        
        data['n_judgments_surviving'] = n_judgments_surviving
        data['n_judgments_total'] = len(all_pairs_noq21)
        
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        print(f"Updated {path} (removed q21)")
    
    # --- Update audit file ---
    audit_new = dict(audit)
    audit_new['judgments'] = [j for j in J if j['query_id'] != 'q21']
    
    # Recompute summary fields
    audit_new['exclusion_note'] = {
        'excluded_query': 'q21',
        'reason': 'Calibration-only per DOUBLE_ANNOTATION_PREP.md Step 0; was erroneously included in annotation pool.',
        'n_judgments_excluded': len(all_pairs_orig) - len(all_pairs_noq21),
    }
    audit_new['n_queries'] = 22
    audit_new['n_judgments'] = len(all_pairs_noq21)
    audit_new['cohen_kappa'] = round(k_unw_new, 3)
    audit_new['weighted_kappa_linear'] = {
        'point_estimate': round(k_w_new, 3),
        'method': 'linear-weighted, without q21',
    }
    audit_new['pabak'] = round(k_pabak_new, 3)
    
    with open(audit_path, 'w', encoding='utf-8') as f:
        json.dump(audit_new, f, indent=2)
    print(f"Updated {audit_path} (removed q21 judgments)")
    
    print("\n=== SUMMARY ===")
    print(f"q21 excluded from all v3 analysis files.")
    print(f"Judgments: 507 -> 490 (17 removed)")
    print(f"Queries: 23 -> 22")

if __name__ == '__main__':
    main()