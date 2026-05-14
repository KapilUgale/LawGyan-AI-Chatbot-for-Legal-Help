import sys
import re

def fix_file(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()

    # Reconfigure stdout for utf-8
    if 'sys.stdout.reconfigure' not in content:
        content = 'import sys\ntry:\n    sys.stdout.reconfigure(encoding="utf-8")\nexcept:\n    pass\n' + content

    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)

fix_file('app.py')
fix_file('database.py')
print("Fixed encoding issue.")
