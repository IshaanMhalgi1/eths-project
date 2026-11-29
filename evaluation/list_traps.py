import json
qrels_exp = json.load(open('data/qrels_expanded.json', encoding='utf-8'))
for q in qrels_exp:
    if q['query_id'] in ['q22', 'q23', 'q24', 'q44', 'q53', 'q61']:
        print(f'{q["query_id"]}: {q["query_text"]}')