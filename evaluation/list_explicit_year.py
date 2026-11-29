import json
qrels_exp = json.load(open('data/qrels_expanded.json', encoding='utf-8'))
explicit_year = [q for q in qrels_exp if q.get('temporal_type') == 'explicit_year']
print(f'Total explicit_year queries: {len(explicit_year)}')
for q in explicit_year:
    print(f'  {q["query_id"]}: {q["query_text"]}')