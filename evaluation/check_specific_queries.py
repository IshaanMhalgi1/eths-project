import json

qrels_exp = json.load(open('data/qrels_expanded.json', encoding='utf-8'))
for q in qrels_exp:
    if q['query_id'] in ['q57', 'q2', 'q4', 'q102', 'q103', 'q104', 'q105', 'q106', 'q107', 'q108', 'q109', 'q110']:
        print(f'{q["query_id"]}: {q["query_text"]} temporal_type={q.get("temporal_type")} refs={len(q.get("relevant_doc_ids",[]))}')