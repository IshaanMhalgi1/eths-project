import json
qrels_exp = json.load(open('data/qrels_expanded.json', encoding='utf-8'))
for q in qrels_exp:
    if q['query_id'] in ['q22', 'q23', 'q102', 'q103', 'q104']:
        print(f'{q["query_id"]}: {q["query_text"]} temporal_type={q.get("temporal_type")} refs={len(q.get("relevant_doc_ids",[]))}')