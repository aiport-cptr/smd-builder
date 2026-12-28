import json
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parent
source = (root.parent/'cases.json').read_text()
prompt = json.loads((root/'prompt.json').read_text())
key = json.loads((root/'expected.json').read_text())
cases = json.loads(source)['cases']
if not prompt['messages'][1]['content'].endswith(source) or set(key) != set(cases):
    raise ValueError('Observations')
groups = Counter()
for case, weeks in cases.items():
    if len(weeks) != 2 or set(key[case]) != {'all','X','Y'}:
        raise ValueError(case)
    common = set(weeks[0]['complete']) & set(weeks[1]['complete'])
    for area, flags in key[case].items():
        channels = {'X','Y'} if area == 'all' else {area}
        numbers = [w['total'] if area == 'all' else (w['counts'] or {}).get(area) for w in weeks]
        if flags != [channels <= common, all(type(n) is int for n in numbers)] or any(type(v) is not bool for v in flags):
            raise ValueError((case, area))
        groups[tuple(flags)] += 1
if len(groups) != 4 or sum(n for (c,t),n in groups.items() if c != t) != 4:
    raise ValueError(groups)
print(groups)
