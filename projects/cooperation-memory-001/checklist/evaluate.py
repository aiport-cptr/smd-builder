"""Read both original replies without modifying their values."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parent
key = json.loads((root.parent/'expected.json').read_text())
cases = json.loads((root.parent/'cases.json').read_text())['cases']
areas = ('all', 'X', 'Y')
pairs = [(k, a) for k in key for a in areas]
for name in ('protocol', 'checklist'):
    raw = json.loads((root/(name+'.raw.json')).read_text())
    content = raw['message']['content']
    start = content.index('{')
    block = content[start:content.rindex('}')+1]
    answer = json.loads(block)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'answer.json'
        path.write_text(block)
        result = subprocess.run([sys.executable, str(root.parent/'runs/check.py'), str(path)],
                                capture_output=True, text=True)
        print(name, raw['done_reason'], result.returncode, result.stderr.strip())
    for k, target in key.items():
        row = answer[k]
        print(k, 'wrong', [a for a in (*areas, 'attitude') if row[a] != target[a]],
              'missing', sorted(set(target['request'])-set(row['request'])),
              'extra', sorted(set(row['request'])-set(target['request'])))
    for null in (False, True):
        group = [(k,a) for k,a in pairs if (key[k][a] is None) == null]
        print('null' if null else 'numbers', sum(answer[k][a] == key[k][a] for k,a in group), len(group))
    if name != 'checklist':
        continue
    header = 'case,area,covered,counted'
    before = content[:start]
    if before.count(header) != 1:
        raise ValueError('CSV header')
    lines = before[before.index(header):].split('\n\n')[0].splitlines()
    table = {}
    for k,a,c,n in csv.reader(lines[1:]):
        if (k,a) in table or ' ' in c+n:
            raise ValueError('CSV row')
        table[k,a] = (json.loads(c), json.loads(n))
    if set(table) != set(pairs) or any(type(v) != bool for row in table.values() for v in row):
        raise ValueError('Invalid pairs or flags')
    errors = [0,0,0]
    for k,a in pairs:
        observations = cases[k]
        channels = {'X','Y'} if a == 'all' else {a}
        covered = all(channels <= set(r['complete']) for r in observations)
        counted = all((r['total'] if a=='all' else (r['counts'] or {}).get(a)) is not None
                      for r in observations)
        c,n = table[k,a]
        value = answer[k][a]
        valid = type(value) is int if c and n else value is None
        print(k,a,'reported',c,n,'expected',covered,counted,'decision',valid)
        errors = [x+y for x,y in zip(errors, (c!=covered,n!=counted,not valid))]
    print('correct covered, counted, decision:', [9-e for e in errors])
