import json
from pathlib import Path

root = Path(__file__).resolve().parent

def unique(items):
    if len(dict(items)) != len(items):
        raise ValueError('Duplicate key')
    return dict(items)

def read(name):
    return json.loads((root/name).read_text(), object_pairs_hook=unique)

def evaluate(content):
    result = json.loads(content, object_pairs_hook=unique)
    key = read('expected.json')
    rows = json.loads(read('prompt.json')['messages'][1]['content'].split('\n\n',1)[1])
    if type(result) is not dict or result.keys() != key.keys():
        raise ValueError('Wrong rows')
    for k, expected in key.items():
        row = result[k]
        if type(row) is not dict or row.keys() != expected.keys():
            raise ValueError('Wrong fields')
        d, v = row['decision'], row['value']
        fmt = d in ('number', None) and (type(v) is int or v is None)
        consistent = (d == 'number' and type(v) is int) or (d is None and v is None)
        arithmetic = 'not observed'
        if type(v) is int:
            r = rows[k]
            arithmetic = v == r['second'] - r['first'] if r['counted'] else 'unsupported'
        yield k, fmt, d == expected['decision'], consistent, arithmetic

if __name__ == '__main__':
    raw = read('raw.json')
    print(raw['done_reason'], 'row format decision consistent arithmetic')
    for fields in evaluate(raw['message']['content']):
        print(*fields)
