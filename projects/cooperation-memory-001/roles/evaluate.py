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
    runs, texts, formats = [], [], []
    hits = pairs = 0
    for name in ('ft_then_tf','tf_then_ft'):
        raw = json.loads((root/(name+'.raw.json')).read_text())
        strict, rows = score(raw['message']['content'],key[name]['D'])
        prompt = json.loads((root/(name+'.json')).read_text())
        weeks = json.loads(prompt['messages'][1]['content'].split('\n\n')[1])['D']
        runs.append(rows)
        texts.append(raw['message']['content'])
        formats.append(strict)
        either = [weeks['first']['Y'][f] or weeks['second']['Y'][f]
                  for f in ('in_complete','has_integer_count')]
        print(name, 'Y OR match', all(x is y for x,y in zip(rows['Y'][1],either)))
        print(name, raw['done_reason'], 'strict', strict)
        previous = {'X':[False,False], 'Y':[True,True]}
        print('previous constant match',strict and all(rows[c][1]==previous[c] for c in previous))
        for channel,(expected,values,ok) in rows.items():
            print(channel,'previous constant match',all(x is y for x,y in zip(values,previous[channel])))
            for week in ('first','second'):
                flags = weeks[week][channel]
                copied = [flags['in_complete'], flags['has_integer_count']]
                print(channel,week,'match',all(x is y for x,y in zip(values,copied)))
            hits += sum(ok)
            pairs += all(ok)
            print(channel, 'expected',expected,'returned',values,'correct',ok)
    for channel in ('X','Y'):
        print(channel, runs[0][channel][1], '->', runs[1][channel][1])
    print('flags',hits,'/ 8, pairs',pairs,'/ 4')
    print('identical text',texts[0]==texts[1])
    print('identical strict values',all(formats) and json.loads(texts[0])==json.loads(texts[1]))
