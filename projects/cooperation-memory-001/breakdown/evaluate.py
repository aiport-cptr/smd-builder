import json
from pathlib import Path

root = Path(__file__).resolve().parent
key = json.loads((root/'expected.json').read_text())
fields = ('covered', 'counted')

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
    total = 0
    texts = []
    for name, target in key.items():
        raw = json.loads((root/(name+'.raw.json')).read_text())
        texts.append(raw['message']['content'])
        strict, rows = score(texts[-1],target['D'])
        hits = sum(sum(r[2]) for r in rows.values())
        total += hits
        print(name,raw['done_reason'],'strict',strict,hits,'/ 6')
        for area, detail in rows.items():
            print(area,'expected, returned, correct:',detail)
    print(total,'/ 12, identical content:',texts[0]==texts[1])
