import json
from pathlib import Path

root = Path(__file__).resolve().parent
key = json.loads((root/'expected.json').read_text())
fields = ('in_complete', 'has_integer_count')

def unique(items):
    if len(dict(items)) != len(items):
        raise ValueError('Duplicate key')
    return dict(items)

def score(content, target):
    obj = json.loads(content, object_pairs_hook=unique)
    areas = obj.get('D') if type(obj) is dict else None
    strict = type(areas) is dict and set(obj)=={'D'} and set(areas)==set(target)
    rows = {}
    for area, expected in target.items():
        row = areas.get(area) if type(areas) is dict else None
        row = row if type(row) is dict else {}
        values = [row.get(f) for f in fields]
        strict &= set(row)==set(fields) and all(type(v) is bool for v in values)
        rows[area] = (expected, values, [x is y for x,y in zip(values,expected)])
    return strict, rows

if __name__ == '__main__':
    runs = []
    hits = pairs = 0
    for name in ('with_breakdown','without_breakdown'):
        raw = json.loads((root/(name+'.raw.json')).read_text())
        strict, rows = score(raw['message']['content'],key[name]['D'])
        runs.append(rows)
        print(name, raw['done_reason'], 'strict', strict)
        for channel,(expected,values,ok) in rows.items():
            hits += sum(ok)
            pairs += all(ok)
            print(channel, 'expected',expected,'returned',values,'correct',ok)
    for channel in ('X','Y'):
        print(channel, runs[0][channel][1], '->', runs[1][channel][1])
    print('flags',hits,'/ 8, pairs',pairs,'/ 4')
