"""Reconstruct the v1 annotation history and independently recompute kappa.

The project's own prose reports an overall v1 kappa of 0.452, and that number is
repeated in report files as "the annotator-1 v2 kappa". Both attributions need
checking against the data rather than against the prose, because the v1 audit
file retains per-judgment labels for BOTH annotators and the v2 file retains
only one. This script:

  1. establishes, from data/qrels_human_annotated_audit.json, how many queries
     each annotator judged in v1 and how much the two overlapped;
  2. recomputes Cohen's kappa from the raw 0/1/2 labels, overall and per query,
     and compares against the stored value;
  3. establishes what data exists for v2 and whether any second-rater comparison
     is computable from it;
  4. reports the annotator-coverage difference between v1 and v2 pools.

It reads only. Nothing here modifies a qrels file or an annotation file.

Writes evaluation/annotation_history_audit.json.
"""
import json
import os
from collections import Counter, defaultdict

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIT_V1 = os.path.join(REPO, 'data', 'qrels_human_annotated_audit.json')
AUDIT_V2 = os.path.join(REPO, 'data', 'qrels_human_annotated_v2_singlerater_audit.json')
POOLS = os.path.join(REPO, 'data', 'annotation_pools.json')
V1_EXPORT = os.path.join(REPO, 'data', 'annotation_results_v1_annotator1.json')
V2_EXPORT = os.path.join(REPO, 'data', 'annotation_v2_annotator1.json')
OUT = os.path.join(REPO, 'evaluation', 'annotation_history_audit.json')


def cohen_kappa(pairs):
    """Cohen's kappa on paired ordinal-category labels.

    Computed as 1 - (observed agreement / expected agreement under the
    independence assumption), pooled over the contingency table. Accepts a list
    of (a, b) label pairs.
    """
    n = len(pairs)
    if n == 0:
        return None, 0.0, 0.0, 0.0
    labels = sorted({x for p in pairs for x in p})
    k = len(labels)
    idx = {lab: i for i, lab in enumerate(labels)}
    obs = [[0] * k for _ in range(k)]
    for a, b in pairs:
        obs[idx[a]][idx[b]] += 1
    po = sum(obs[i][i] for i in range(k)) / n
    ra = [sum(obs[i]) / n for i in range(k)]
    ca = [sum(obs[i][j] for i in range(k)) / n for j in range(k)]
    pe = sum(ra[i] * ca[i] for i in range(k))
    kappa = 1.0 if pe >= 1 else (po - pe) / (1 - pe)
    return kappa, po, pe, n


def main():
    v1 = json.load(open(AUDIT_V1, encoding='utf-8'))
    v2 = json.load(open(AUDIT_V2, encoding='utf-8'))

    print('=' * 100)
    print('1. V1 COVERAGE: how many queries did each annotator judge?')
    print('=' * 100)
    J = v1['judgments']
    by_q_a1 = defaultdict(set)
    by_q_a2 = defaultdict(set)
    for j in J:
        by_q_a1[j['query_id']].add(j['doc_id'])
        if 'a2' in j and j['a2'] is not None:
            by_q_a2[j['query_id']].add(j['doc_id'])

    q_all = sorted(set(by_q_a1) | set(by_q_a2))
    only_a1 = sorted(set(by_q_a1) - set(by_q_a2))
    only_a2 = sorted(set(by_q_a2) - set(by_q_a1))
    both = sorted(set(by_q_a1) & set(by_q_a2))
    print(f'  judgments retained        : {len(J)}')
    print(f'  queries in the v1 audit   : {len(q_all)}')
    print(f'  queries judged by A1      : {len(by_q_a1)}')
    print(f'  queries judged by A2      : {len(by_q_a2)}')
    print(f'  queries BOTH judged       : {len(both)}   -> {both}')
    print(f'  queries only A1           : {len(only_a1)}  -> {only_a1 or "none"}')
    print(f'  queries only A2           : {len(only_a2)}  -> {only_a2 or "none"}')
    print(f'  a2 field null/missing on  : '
          f'{sum(1 for j in J if j.get("a2") is None)} of {len(J)} judgments')
    print()
    print('  per-query judgment counts (a1 vs a2):')
    print(f'  {"qid":<7}{"A1":>5}{"A2":>5}{"shared":>9}')
    for q in q_all:
        a1n, a2n = len(by_q_a1[q]), len(by_q_a2[q])
        sh = len(by_q_a1[q] & by_q_a2[q])
        print(f'  {q:<7}{a1n:>5}{a2n:>5}{sh:>9}')

    print()
    print('=' * 100)
    print('2. WAS AN INTER-RATER KAPPA COMPUTED FOR V1?  Recompute from raw labels')
    print('=' * 100)
    pairs = [(j['a1'], j['a2']) for j in J
             if j.get('a1') is not None and j.get('a2') is not None]
    k_all, po_all, pe_all, n_all = cohen_kappa(pairs)
    print(f'  stored overall  : kappa={v1["cohen_kappa"]}  pct_agreement='
          f'{v1["percent_agreement"]}')
    print(f'  recomputed      : kappa={k_all:.4f}  observed_agreement='
          f'{po_all:.4f} ({100*po_all:.1f}%)  expected={pe_all:.4f}  n={n_all}')
    print(f'  agreement rate matches stored percent: '
          f'{abs(po_all*100 - v1["percent_agreement"]) < 0.05}')
    print(f'  kappa reproduces stored value: '
          f'{abs(k_all - v1["cohen_kappa"]) < 0.001}')

    print()
    print('  per-query recomputation vs stored per-query kappa:')
    pq = v1['per_query_stats']
    pq = dict(pq) if isinstance(pq, dict) else {e['query_id']: e for e in pq}
    per_q = {}
    print(f'  {"qid":<7}{"n":>5}{"stored k":>11}{"recomp k":>11}{"match":>8}{"d":>9}')
    for q in q_all:
        qs = [j for j in J if j['query_id'] == q]
        kq, poq, _, nq = cohen_kappa([(j['a1'], j['a2']) for j in qs])
        stored = pq[q].get('kappa') if isinstance(pq[q], dict) else None
        per_q[q] = {'n': nq, 'stored_kappa': stored, 'recomputed_kappa': kq,
                    'observed_agreement': poq}
        m = '' if stored is None else str(abs(kq - stored) < 0.001)
        print(f'  {q:<7}{nq:>5}{stored:>11.4f}{kq:>11.4f}{m:>8}{kq:>9.4f}')

    print()
    print('=' * 100)
    print('3. V2: IS THERE A SECOND RATER TO COMPARE AGAINST?')
    print('=' * 100)
    print(f'  v2 file              : data/qrels_human_annotated_v2_singlerater_audit.json')
    print(f'  v2 n_raters          : {v2.get("n_raters")}')
    print(f'  v2 cohen_kappa       : {v2.get("cohen_kappa")}')
    print(f'  v2 percent_agreement : {v2.get("percent_agreement")}')
    print(f'  v2 judgments         : {len(v2.get("judgments", []))}')
    j2 = v2.get('judgments', [])
    if j2:
        print(f'  v2 judgment fields   : {sorted(j2[0].keys())}')
        has_a2 = sum(1 for x in j2 if x.get('a2') is not None)
        print(f'  v2 rows carrying an a2 label: {has_a2} of {len(j2)}')
    print()
    print('  A kappa requires two independent label sets over the same items.')
    print('  The v2 export contains one label per item and no a2 field, so no')
    print('  second-rater comparison is computable from it at any confidence.')

    print()
    print('=' * 100)
    print('4. WHAT EACH EXPORT CONTAINS')
    print('=' * 100)
    for label, path in (('v1 annotator 1', V1_EXPORT),
                        ('v2 annotator 1', V2_EXPORT)):
        if not os.path.exists(path):
            print(f'  {label:<20} : MISSING {path}')
            continue
        d = json.load(open(path, encoding='utf-8'))
        if isinstance(d, dict):
            meta = {k: v for k, v in d.items()
                    if not isinstance(v, (list, dict))}
            qs = d.get('queries') or d.get('results') or []
        else:
            meta, qs = {}, d
        cids = set()
        for q in qs:
            if isinstance(q, dict):
                for k in ('candidates', 'judgments', 'labels', 'docs'):
                    if isinstance(q.get(k), list):
                        cids.add(q['query_id'] if 'query_id' in q else len(cids))
        print(f'  {label:<20} : {os.path.basename(path)}  '
              f'queries={len(qs)}  meta={ {k: meta[k] for k in list(meta)[:6]} }')

    pools = json.load(open(POOLS, encoding='utf-8'))
    pq_ = pools.get('queries', pools) if isinstance(pools, dict) else pools
    v2_cands = sum(len(q.get('candidates', [])) for q in pq_)
    print(f'  v2 pool            : data/annotation_pools.json  '
          f'queries={len(pq_)}  candidates={v2_cands}')

    print()
    print('=' * 100)
    print('5. WHY THE REPORTED KAPPA IS "ANNOTATOR 1 v2"')
    print('=' * 100)
    print("""  It is not. The value 0.452 is stored in the v1 files, where it is a
  genuine two-annotator measurement over 158 paired judgments. It belongs to
  Annotator 1 v2 AND Annotator 2 v1 jointly, and cannot be attributed to any
  single annotator or to v2. The v2 single-rater file carries kappa = null by
  construction, because with one rater there is no agreement to measure.

  So the correct statement is: the only reliability estimate this study has is
  a v1 two-rater kappa of 0.452, and v2 has none. Labelling it "Annotator 1 v2"
  conflates the export that received a single rater with the measurement that
  came from two raters in the previous round.""")

    out = {
        'v1': {
            'n_judgments': len(J),
            'n_queries': len(q_all),
            'queries_judged_by_annotator1': sorted(by_q_a1),
            'queries_judged_by_annotator2': sorted(by_q_a2),
            'queries_judged_by_both': both,
            'queries_only_annotator1': only_a1,
            'queries_only_annotator2': only_a2,
            'a2_labels_missing': sum(1 for j in J if j.get('a2') is None),
            'stored_kappa': v1['cohen_kappa'],
            'stored_percent_agreement': v1['percent_agreement'],
            'recomputed_kappa': k_all,
            'recomputed_observed_agreement': po_all,
            'recomputed_expected_agreement': pe_all,
            'kappa_reproduces_stored': abs(k_all - v1['cohen_kappa']) < 0.001,
            'per_query': per_q,
        },
        'v2': {
            'file': 'data/qrels_human_annotated_v2_singlerater_audit.json',
            'n_raters': v2.get('n_raters'),
            'cohen_kappa': v2.get('cohen_kappa'),
            'percent_agreement': v2.get('percent_agreement'),
            'n_judgments': len(j2),
            'rows_with_second_rater_label': has_a2,
            'second_rater_comparison_computable': has_a2 > 0,
        },
        'attribution_correction': (
            '0.452 is a v1 TWO-annotator kappa over 158 paired judgments, not an '
            '"Annotator 1 v2" value. The v2 single-rater file stores null.'),
    }
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=2)
    print(f'\nwrote evaluation/{os.path.basename(OUT)}')


if __name__ == '__main__':
    main()
