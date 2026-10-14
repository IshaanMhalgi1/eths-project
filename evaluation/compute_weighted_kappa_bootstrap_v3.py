"""Compute weighted kappa (linear), 3x3 confusion matrix, and query-clustered
bootstrap CI for both unweighted and weighted kappa on v3 labels.
"""
import json
import os
import sys
import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIT_V3 = os.path.join(REPO, 'data', 'qrels_human_annotated_v2_audit.json')
OUT = os.path.join(REPO, 'evaluation', 'annotation_history_audit_v3.json')
N_BOOT = 20000
SEED = 20261014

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

def confusion_matrix(pairs):
    cm = np.zeros((3, 3), dtype=int)
    for a, b in pairs:
        cm[a, b] += 1
    return cm

def main():
    audit = json.load(open(AUDIT_V3, encoding='utf-8'))
    J = audit['judgments']

    by_query = {}
    for j in J:
        by_query.setdefault(j['query_id'], []).append(j)

    all_pairs = [(j['a1'], j['a2']) for j in J]
    cm = confusion_matrix(all_pairs)

    k_unweighted = cohen_kappa(all_pairs)
    k_weighted = weighted_kappa_linear(all_pairs)

    print(f"Total judgments: {len(all_pairs)}")
    print(f"Annotator 1 label distribution: 0={sum(1 for j in J if j['a1']==0)}, 1={sum(1 for j in J if j['a1']==1)}, 2={sum(1 for j in J if j['a1']==2)}")
    print(f"Annotator 2 label distribution: 0={sum(1 for j in J if j['a2']==0)}, 1={sum(1 for j in J if j['a2']==1)}, 2={sum(1 for j in J if j['a2']==2)}")
    print(f"Unweighted kappa: {k_unweighted:.4f}")
    print(f"Weighted (linear) kappa: {k_weighted:.4f}")
    print(f"Confusion matrix (A1 rows, A2 cols):\n{cm}")

    # Query-clustered bootstrap
    qids = sorted(by_query.keys())
    rng = np.random.default_rng(SEED)
    boot_unw = []
    boot_w = []

    for _ in range(N_BOOT):
        sample_qids = rng.choice(qids, size=len(qids), replace=True)
        sample_pairs = []
        for q in sample_qids:
            for j in by_query[q]:
                sample_pairs.append((j['a1'], j['a2']))
        boot_unw.append(cohen_kappa(sample_pairs))
        boot_w.append(weighted_kappa_linear(sample_pairs))

    boot_unw = np.array(boot_unw)
    boot_w = np.array(boot_w)

    ci_unw = (np.percentile(boot_unw, 2.5), np.percentile(boot_unw, 97.5))
    ci_w = (np.percentile(boot_w, 2.5), np.percentile(boot_w, 97.5))

    print(f"Unweighted 95% CI (clustered): [{ci_unw[0]:.4f}, {ci_unw[1]:.4f}]")
    print(f"Weighted 95% CI (clustered):   [{ci_w[0]:.4f}, {ci_w[1]:.4f}]")

    per_q_weighted = {}
    for q in qids:
        pairs_q = [(j['a1'], j['a2']) for j in by_query[q]]
        per_q_weighted[q] = {
            'n': len(pairs_q),
            'weighted_kappa': weighted_kappa_linear(pairs_q),
            'unweighted_kappa': cohen_kappa(pairs_q),
        }

    result = {
        'version': 'v3',
        'n_queries': len(qids),
        'n_judgments': len(all_pairs),
        'seed': SEED,
        'n_bootstrap': N_BOOT,
        'confusion_matrix': {
            'matrix': cm.tolist(),
            'rows_annotator1': 'A1 labels 0,1,2',
            'cols_annotator2': 'A2 labels 0,1,2',
            'row_sums': cm.sum(axis=1).tolist(),
            'col_sums': cm.sum(axis=0).tolist(),
        },
        'unweighted_kappa': {
            'point_estimate': float(k_unweighted),
            'ci95_clustered': [float(ci_unw[0]), float(ci_unw[1])],
            'n_bootstrap': N_BOOT,
            'seed': SEED,
        },
        'weighted_kappa_linear': {
            'point_estimate': float(k_weighted),
            'ci95_clustered': [float(ci_w[0]), float(ci_w[1])],
            'n_bootstrap': N_BOOT,
            'seed': SEED,
            'per_query': per_q_weighted,
        },
    }

    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2)
    print(f"\nSaved to {OUT}")

if __name__ == '__main__':
    main()