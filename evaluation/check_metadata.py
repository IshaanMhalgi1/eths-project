import json

pools = json.load(open('data/annotation_pools.json', encoding='utf-8'))
queries = pools.get('queries', pools)
for q in queries:
    c = q.get('candidates', [])
    if c:
        m = c[0].get('metadata', {})
        print(f'{q["query_id"]}: sample metadata keys = {list(m.keys())}')
        break