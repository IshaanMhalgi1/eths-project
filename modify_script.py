with open('preprocessing/preprocess_expanded.py', 'r', encoding='utf-8') as f:
    content = f.read()

old_path = "out_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'chunks_expanded.jsonl')"
new_path = "out_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'chunks_expanded_1900.jsonl')"
assert old_path in content, 'out_path line not found'
content = content.replace(old_path, new_path, 1)

old_block = """    # Also update the main chunks.jsonl for the indexer
    main_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'chunks.jsonl')
    with open(main_path, 'w', encoding='utf-8') as f:
        for rec in all_chunks:
            f.write(json.dumps(rec) + '\\n')
    print(f"Also updated {main_path}")
"""
new_block = """    # NOTE: chunks.jsonl (1800-1869) is intentionally NOT overwritten.
    # The new corpus is written only to chunks_expanded_1900.jsonl.
    print("Original chunks.jsonl (1800-1869) left untouched.")
"""
assert old_block in content, 'chunks.jsonl block not found'
content = content.replace(old_block, new_block, 1)

with open('preprocessing/preprocess_expanded.py', 'w', encoding='utf-8', newline='\n') as f:
    f.write(content)
print('Script modified: writes to chunks_expanded_1900.jsonl, preserves chunks.jsonl')
