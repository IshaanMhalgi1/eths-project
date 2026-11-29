import json

qrels_exp = json.load(open('data/qrels_expanded.json', encoding='utf-8'))

# Find queries with 0 references
zero_ref = []
for q in qrels_exp:
    if len(q.get('references', [])) == 0:
        zero_ref.append(q['query_id'])

print(f'Queries with 0 references: {len(zero_ref)}')
print(', '.join(sorted(zero_ref)))

# Check q25 details
for q in qrels_exp:
    if q['query_id'] == 'q25':
        print(f"\nq25: {q['query_text']}")
        print(f"  temporal_type: {q.get('temporal_type')}")
        print(f"  references: {q.get('references', [])}")
        break

# Find good date-trap candidates: explicit_year queries with clear named year
# We want queries where the named year/period is specific, so we can check if docs from wrong decade appear
print('\nExplicit year queries with their named years:')
for q in qrels_exp:
    if q.get('temporal_type') == 'explicit_year':
        # Try to extract year from query_text
        import re
        years = re.findall(r'\b(18\d{2})\b', q.get('query_text', ''))
        if years:
            print(f'  {q["query_id"]}: {q["query_text"]} -> years: {years}')