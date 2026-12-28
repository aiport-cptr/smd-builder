import json
from pathlib import Path

root = Path(__file__).resolve().parent
key = json.loads((root/'expected.json').read_text())

def unique(items):
    if len(dict(items)) != len(items):
        raise ValueError('Duplicate key')
    return dict(items)

def score(content, target):
    obj = json.loads(content, object_pairs_hook=unique)
    row = obj.get('D') if isinstance(obj, dict) else None
    strict = isinstance(row, dict) and set(obj)=={'D'} and set(row)==set(target)
    if not isinstance(row, dict):
        row = {}
    for field in target:
        v = row.get(field)
        strict &= isinstance(v, list) and all(type(x) is str for x in v) and len(v)==len(set(v))
    return strict, {k:row.get(k)==v for k,v in target.items()}, row

if __name__ == '__main__':
    rows = []
    for name in ('with_breakdown','without_breakdown'):
        raw = json.loads((root/(name+'.raw.json')).read_text())
        strict, hits, row = score(raw['message']['content'],key[name]['D'])
        print(name,raw['done_reason'],'strict',strict,hits,row)
        rows.append(row)
    if all('count_keys' in r for r in rows):
        print('count_keys:',rows[0]['count_keys'],'->',rows[1]['count_keys'])
    else:
        print('Missing count_keys')
