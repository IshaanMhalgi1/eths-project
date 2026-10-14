import json

qrels_exp = json.load(open('data/qrels_expanded.json', encoding='utf-8'))
for q in qrels_exp:
    if q['query_id'] == 'q57':
        print(f'{q["query_id"]}: {q["query_text"]} temporal_type={q.get("temporal_type")} refs={len(q.get("relevant_doc_ids",[]))}')
        break
else:
    print('q57 NOT FOUND in qrels_expanded')

qrels_orig = json.load(open('data/qrels_original.json', encoding='utf-8'))
for q in qrels_orig:
    if q['query_id'] == 'q57':
        print(f'ORIGINAL: {q["query_id"]}: {q["query_text"]} temporal_type={q.get("temporal_type")} refs={len(q.get("relevant_doc_ids",[]))}')
        break
else:
    print('q57 NOT FOUND in qrels_original')