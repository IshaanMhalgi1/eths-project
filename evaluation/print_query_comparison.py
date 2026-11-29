import sys
sys.stdout.reconfigure(encoding='utf-8')
import json

pool = json.load(open('data/annotation_pools_v3.json', encoding='utf-8'))
actual_qids = [q['query_id'] for q in pool['queries']]
actual_qtexts = {q['query_id']: q['query_text'] for q in pool['queries']}

planned = [
    ('q1', 'strayed horse reward advertisement'),
    ('q5', 'obituaries deaths 1806'),
    ('q6', 'real estate land for sale 1807'),
    ('q9', 'political news congress 1800 to 1805'),
    ('q11', 'legal public notice sheriff 1800 1810'),
    ('q13', 'news dispatches France Europe before 1808'),
    ('q15', 'medicines apothecary bitters since 1802'),
    ('q17', 'European war news Jeffersonian Era'),
    ('q21', 'War of 1812 navy battles'),
    ('q22', 'British blockade American ports 1813'),
    ('q25', 'Era of Good Feelings Monroe presidency'),
    ('q57', 'Manifest Destiny Polk expansion 1845'),
    ('q34', 'railroad construction Baltimore Ohio 1828'),
    ('q35', 'tariff abominations nullification crisis 1828'),
    ('q36', 'temperance movement societies 1826'),
    ('q43', 'abolitionist movement Liberator Garrison 1831'),
    ('q56', 'telegraph lines expansion 1844'),
    ('q63', 'Dred Scott decision Supreme Court 1857'),
    ('q67', 'Know Nothing party nativism 1855'),
    ('q73', 'Gettysburg battle casualties 1863'),
    ('q75', 'Lincoln assassination 1865'),
    ('q76', 'Reconstruction acts Congress 1867'),
    ('q79', 'Morrill Land Grant colleges 1862'),
]

print('=' * 90)
print('ACTUAL query IDs in annotation_pools_v3.json (sent to annotators):')
print('=' * 90)
for qid in actual_qids:
    print(f'  {qid}: {actual_qtexts.get(qid, "UNKNOWN")}')

print()
print('=' * 90)
print('PLANNED query IDs from DOUBLE_ANNOTATION_PREP.md:')
print('=' * 90)
for qid, qtext in planned:
    print(f'  {qid}: {qtext}')

print()
print('=' * 90)
print('SIDE-BY-SIDE (sorted by position in each list):')
print('=' * 90)
planned_qids = [p[0] for p in planned]
planned_qtexts = dict(planned)
max_len = max(len(actual_qids), len(planned_qids))
print(f'{"ACTUAL":>30}  {"PLANNED":>30}  MATCH')
print('-' * 90)
for i in range(max_len):
    a = actual_qids[i] if i < len(actual_qids) else ''
    p = planned_qids[i] if i < len(planned_qids) else ''
    a_text = actual_qtexts.get(a, '')[:25] if a else ''
    p_text = planned_qtexts.get(p, '')[:25] if p else ''
    if a == p and a:
        match = 'OK'
    elif a and p and a != p:
        match = 'MISMATCH'
    elif not a or not p:
        match = 'SKIP'
    print(f'  {a:<5} {a_text:<25}  {p:<5} {p_text:<25}  {match}')

# Also check set equality
actual_set = set(actual_qids)
planned_set = set(planned_qids)
print()
print('=' * 90)
print('SET COMPARISON:')
print('=' * 90)
print(f'Actual count: {len(actual_qids)}')
print(f'Planned count: {len(planned_qids)}')
print(f'Same set: {actual_set == planned_set}')
extra_in_actual = actual_set - planned_set
missing_in_actual = planned_set - actual_set
if extra_in_actual:
    print(f'Extra in actual: {sorted(extra_in_actual)}')
if missing_in_actual:
    print(f'Missing from actual: {sorted(missing_in_actual)}')