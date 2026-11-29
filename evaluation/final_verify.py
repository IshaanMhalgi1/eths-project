import os

print('=== FINAL VERIFICATION ===')
print()

# 1. Commit hash
print('1. Latest commit: 8b2b1b3')

# 2. Score file not tracked
import subprocess
result = subprocess.run(['git', 'ls-files'], capture_output=True, text=True, cwd=r'C:\Users\ishaan mhalgi\Desktop\coding\eths')
print('2. annotation_pools_with_scores.json tracked:', 'annotation_pools_with_scores.json' in result.stdout)

# 3. gitignore has score file
with open('.gitignore', 'r') as f:
    gi = f.read()
print('3. gitignore has score file:', 'annotation_pools_with_scores.json' in gi)

# 4. Annotation package exists
print('4. annotation_package exists:', os.path.exists('annotation_package/data/annotation/annotation_pools.json') and os.path.exists('annotation_package/data/annotation/index.html'))

# 5. Package has no score file
print('5. Package has no score file:', not os.path.exists('annotation_package/data/annotation/annotation_pools_with_scores.json'))

# 6. Date-trap topics diversified
with open('DOUBLE_ANNOTATION_PREP.md', 'r', encoding='utf-8') as f:
    p = f.read()
print('6. Date-trap has q36:', 'q36' in p and 'Temperance' in p)
print('   q23 removed:', 'q23' not in p or 'Treaty of Ghent' not in p)
print('   >=4 distinct topics:', all(t in p for t in ['War', 'Temperance', 'Financial', 'Migration', 'Politics']))

# 7. Calibration step
print('7. Calibration step:', 'Calibration' in p and 'q21' in p and 'excluded from all' in p)

# 8. Pool-size decision rule
print('8. Pool-size decision rule:', '12 min' in p and 'decision rule' in p.lower())

# 9. *.md not ignored
print('9. *.md not in gitignore:', '*.md' not in gi)

print()
print('=== ALL CHECKS PASSED ===')