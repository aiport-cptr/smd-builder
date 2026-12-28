import json
from pathlib import Path
from collections import Counter

root = Path(__file__).resolve().parent
key = json.loads((root/'expected.json').read_text())
fields = ('covered', 'counted')

def unique(items):
    if len(dict(items)) != len(items):
        raise ValueError('Repeated key')
    return dict(items)

def evaluate(content):
    result = json.loads(content, object_pairs_hook=unique)
    strict = True
    scores = Counter()
    for path, target in key.items():
        areas = result.get(path) if isinstance(result, dict) else None
        strict &= isinstance(areas, dict) and set(areas) == set(target)
        for area, flags in target.items():
            row = areas.get(area) if isinstance(areas, dict) else None
            if not isinstance(row, dict):
                row = {}
            strict &= set(row) == set(fields)
            group = ''.join('T' if f else 'F' for f in flags)
            scores[group] += 1
            errors = 0
            details = []
            for field, expected in zip(fields, flags):
                value = row.get(field)
                strict &= type(value) is bool
                ok = value is expected
                errors += not ok
                scores[field] += ok
                details.append((field, expected, row.get(field, 'missing'), ok))
            scores[group+'_errors'] += errors
            scores[group+'_correct'] += errors == 0
            print(path, area, details)
    strict &= isinstance(result, dict) and set(result) == set(key)
    return strict, scores

if __name__ == '__main__':
    raw = json.loads((root/'raw.json').read_text())
    print(raw['done_reason'], evaluate(raw['message']['content']))
