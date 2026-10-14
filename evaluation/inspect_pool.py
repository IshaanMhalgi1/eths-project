import json
import re

pools = json.load(open('data/annotation_pools.json', encoding='utf-8'))
queries = pools.get('queries', pools)
print('Pool file:', len(queries), 'queries')
total = 0
for q in queries:
    cands = q.get('candidates', [])
    total += len(cands)
    qtext = q.get('query_text', '')
    print(f'  {q["query_id"]}: {len(cands)} candidates  qtext={qtext[:60]}')
print('Total candidates:', total)

txt = json.dumps(pools)
has_scores = bool(re.search(r'(bm25|dense|hybrid|score|rrf)', txt, re.I))
print('Contains retriever score terms:', has_scores)

for q in queries[:3]:
    cands = q.get('candidates', [])
    sources = [c.get('source_retriever', '?') for c in cands[:10]]
    print(f'  {q["query_id"]} first 10 sources: {sources}')