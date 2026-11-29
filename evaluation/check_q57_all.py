import json

# Check qrels_small
qrels_small = json.load(open('data/qrels_small.json', encoding='utf-8'))
for q in qrels_small:
    if q['query_id'] == 'q57':
        print(f'SMALL: {q["query_id"]}: {q["query_text"]} refs={len(q.get("relevant_doc_ids",[]))}')
        break
else:
    print('q57 NOT FOUND in qrels_small')

# Check all qrels files
for fname in ['qrels.json', 'qrels_human_annotated.json']:
    try:
        d = json.load(open(f'data/{fname}', encoding='utf-8'))
        for q in d.get('queries', []):
            if q.get('query_id') == 'q57':
                print(f'{fname}: {q}')
    except Exception as e:
        print(f'{fname}: error {e}')