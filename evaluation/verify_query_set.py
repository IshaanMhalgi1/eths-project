"""Compare actual annotation queries against DOUBLE_ANNOTATION_PREP.md plan."""
import json
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(REPO, 'data')

def load_json(path):
    raw = open(path, 'rb').read()
    for enc in ('utf-8', 'utf-8-sig', 'latin-1'):
        try:
            return json.loads(raw.decode(enc))
        except (UnicodeDecodeError, json.JSONDecodeError):
            continue
    return json.loads(raw.decode('utf-8', errors='replace'))

# Read audit file to get actual query IDs
audit = load_json(os.path.join(DATA, 'qrels_human_annotated_v2_audit.json'))
actual_qids = sorted(set(j['query_id'] for j in audit['judgments']))

# Read final qrels for query texts
final = load_json(os.path.join(DATA, 'qrels_human_annotated_v2.json'))
query_meta = {q['query_id']: q for q in final['queries']}

# Planned queries from DOUBLE_ANNOTATION_PREP.md
# Core (10): q1, q5, q6, q9, q11, q13, q15, q17, q21, q22
# Re-adjudication (2): q25, q57
# Date-trap (6): q34, q35, q36, q43, q56, q63
# No-date control (5): q67, q73, q75, q76, q79
# q21 is for calibration only, NOT part of the study

planned_qids_excl_q21 = [
    'q1', 'q5', 'q6', 'q9', 'q11', 'q13', 'q15', 'q17', 'q22',
    'q25', 'q57',
    'q34', 'q35', 'q36', 'q43', 'q56', 'q63',
    'q67', 'q73', 'q75', 'q76', 'q79',
]
planned_qids_with_q21 = planned_qids_excl_q21 + ['q21']

actual_set = set(actual_qids)
planned_excl_set = set(planned_qids_excl_q21)
planned_with_set = set(planned_qids_with_q21)

print("=" * 70)
print("QUERY SET COMPARISON")
print("=" * 70)
print(f"\nActual queries in audit file: {len(actual_qids)}")
print(f"  {actual_qids}")
print(f"\nPlanned (excl q21/calibration): {len(planned_qids_excl_q21)} queries")
print(f"  {sorted(planned_qids_excl_q21)}")
print(f"\nPlanned (incl q21): {len(planned_qids_with_q21)} queries")
print(f"  {sorted(planned_qids_with_q21)}")

if actual_set == planned_excl_set:
    print("\n  MATCH: Actual matches planned (excluding q21 calibration)")
elif actual_set == planned_with_set:
    print("\n  MATCH: Actual matches planned (INCLUDING q21)")
else:
    print("\n  MISMATCH: Actual does not match planned")
    
    extra = actual_set - planned_with_set
    missing = planned_with_set - actual_set
    
    if extra:
        print(f"\n  Extra queries (in actual, not in plan):")
        for q in sorted(extra):
            qobj = query_meta.get(q, {})
            print(f"    {q}: {qobj.get('query_text', 'N/A')}")
    if missing:
        print(f"\n  Missing queries (in plan, not in actual):")
        for q in sorted(missing):
            print(f"    {q}")
    
    actual_excl_q21 = actual_set - {'q21'}
    if actual_excl_q21 == planned_excl_set:
        print("\n  MATCH (excl q21): The remaining 22 queries match the plan exactly.")
    else:
        extra2 = actual_excl_q21 - planned_excl_set
        missing2 = planned_excl_set - actual_excl_q21
        if extra2:
            print(f"\n  Extra (excl q21): {sorted(extra2)}")
        if missing2:
            print(f"\n  Missing (excl q21): {sorted(missing2)}")

# Check q21
print("\n" + "=" * 70)
print("q21 CHECK")
print("=" * 70)
if 'q21' in actual_set:
    n_q21 = sum(1 for j in audit['judgments'] if j['query_id'] == 'q21')
    text = query_meta.get('q21', {}).get('query_text', 'N/A')
    print(f"  q21 WAS included in annotation exports ({n_q21} judgments)")
    print(f"  Query: '{text}'")
    print(f"  Query metadata: corpus={query_meta.get('q21', {}).get('corpus', 'N/A')}, "
          f"temporal_type={query_meta.get('q21', {}).get('temporal_type', 'N/A')}")
    print(f"\n  DOUBLE_ANNOTATION_PREP.md says q21 is for calibration ONLY.")
    print(f"  Including q21 in the study pool means: either calibration was skipped,")
    print(f"  or q21 was added to the study pool by mistake.")
else:
    print("  q21 was NOT included in annotation exports.")

# Check pool file
print("\n" + "=" * 70)
print("POOL FILE CHECK")
print("=" * 70)
pool_v3 = os.path.join(DATA, 'annotation_pools_v3.json')
pkg_pool = os.path.join(REPO, 'annotation_package', 'data', 'annotation', 'annotation_pools.json')

if os.path.exists(pool_v3):
    pool = load_json(pool_v3)
    pool_qids = sorted(q['query_id'] for q in pool['queries'])
    print(f"  annotation_pools_v3.json: {len(pool_qids)} queries")
    print(f"  {pool_qids}")
else:
    print(f"  {pool_v3}: NOT FOUND")

if os.path.exists(pkg_pool):
    pool = load_json(pkg_pool)
    pool_qids = sorted(q['query_id'] for q in pool['queries'])
    print(f"  annotation_package pool: {len(pool_qids)} queries")
    print(f"  {pool_qids}")
    print(f"  Version: {pool.get('version', 'unknown')}")
else:
    print(f"  {pkg_pool}: NOT FOUND")

# Check for calibration evidence
print("\n" + "=" * 70)
print("CALIBRATION CHECK")
print("=" * 70)
cal_files = [f for f in os.listdir(DATA) if 'calibrat' in f.lower() or 'step0' in f.lower()]
if cal_files:
    print(f"  Calibration-related files in data/: {cal_files}")
else:
    print("  No calibration-related files found in data/")

cal_eval = [f for f in os.listdir(os.path.join(REPO, 'evaluation')) if 'calibrat' in f.lower() or 'step0' in f.lower()]
if cal_eval:
    print(f"  Calibration-related files in evaluation/: {cal_eval}")

# Check DOUBLE_ANNOTATION_PREP.md for calibration section
prep_path = os.path.join(REPO, 'DOUBLE_ANNOTATION_PREP.md')
if os.path.exists(prep_path):
    with open(prep_path, 'r', encoding='utf-8') as f:
        prep_text = f.read()
    if 'calibration' in prep_text.lower() or 'Step 0' in prep_text:
        print(f"\n  Calibration section found in DOUBLE_ANNOTATION_PREP.md")
        # Extract calibration section
        lines = prep_text.split('\n')
        in_cal = False
        for i, line in enumerate(lines):
            if 'calibration' in line.lower() or 'Step 0' in line:
                in_cal = True
            if in_cal:
                print(f"    {line}")
                if line.strip() == '' and i > 0 and in_cal and lines[i-1].strip() == '':
                    break
                if i - lines.index([l for l in lines if 'calibration' in l.lower() or 'Step 0' in l][0]) > 30:
                    break