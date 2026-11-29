import json

pools = json.load(open('data/annotation_pools.json', encoding='utf-8'))
queries = pools.get('queries', pools)
for q in queries:
    cands = q.get('candidates', [])
    a1 = sum(1 for c in cands if c.get('relevance_annotator1') is not None)
    a2 = sum(1 for c in cands if c.get('relevance_annotator2') is not None)
    print(f'{q["query_id"]}: {len(cands)} candidates, A1={a1}, A2={a2}')

# Also check the v2 A1 export
v2 = json.load(open('data/annotation_v2_annotator1.json', encoding='utf-8'))
total_a1 = 0
for q in v2['queries']:
    total_a1 += len(q['candidates'])
print(f'\nv2 A1 export total candidates: {total_a1}')