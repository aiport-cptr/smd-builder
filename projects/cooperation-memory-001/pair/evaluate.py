import json
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
key = json.loads((root.parent/'expected.json').read_text())
for name in ['summary', 'protocol']:
    raw = json.loads((root/(name+'.raw.json')).read_text())
    block = raw['message']['content'].split('```json\n')[1].split('```')[0]
    path = root/(name+'.answer.json')
    if not path.exists():
        path.write_text(block)
    if path.read_text() != block:
        raise ValueError('Edited answer')
    run = subprocess.run([sys.executable, str(root.parent/'runs/check.py'), str(path)],
                         capture_output=True, text=True)
    print(name, run.returncode, run.stderr.strip())
    answer = json.loads(block)
    for k, target in key.items():
        row = answer[k]
        print(k, 'wrong:', [f for f in ('all','X','Y','attitude') if row[f]!=target[f]],
              'missing:', sorted(set(target['request'])-set(row['request'])),
              'extra:', sorted(set(row['request'])-set(target['request'])))
