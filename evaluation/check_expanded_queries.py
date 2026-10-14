import json

# Check which queries are in qrels_expanded but not in v2
qrels_exp = json.load(open('data/qrels_expanded.json', encoding='utf-8'))
v2_queries = {'q10','q9','q14','q33','q31','q42','q71','q1','q3','q101'}

# Find q25, q57 and others
all_expanded = [q['query_id'] for q in qrels_exp]
print('Total expanded queries:', len(all_expanded))

# Find date-trap candidates: queries with explicit year that could have docs from wrong decade
for q in qrels_exp:
    qid = q['query_id']
    if qid in ['q25','q57']:
        print(f'{qid}: {q.get("query_text","")} temporal_type={q.get("temporal_type")}')

# List all queries with temporal_type
print('\nAll queries by temporal_type:')
by_type = {}
for q in qrels_exp:
    tt = q.get('temporal_type', 'unknown')
    by_type.setdefault(tt, []).append(q['query_id'])
for tt, qids in by_type.items():
    print(f'  {tt}: {sorted(qids)}')

# Show which expanded queries are not in v2
not_in_v2 = [q for q in all_expanded if q not in v2_queries]
print(f'\nExpanded queries not in v2 ({len(not_in_v2)}):')
print('  ' + ', '.join(sorted(not_in_v2)))