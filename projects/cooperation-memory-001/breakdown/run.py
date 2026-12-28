import json
from pathlib import Path
import sys
import urllib.request as web

base = Path(__file__).resolve().parent
digest = 'bdbd181c33f2ed1b31c972991882db3cf4d192569092138a7d29e973cd9debe8'
names = ('with_breakdown', 'without_breakdown')
key = json.loads((base/'expected.json').read_text())
inputs = [(base/(n+'.json')).read_bytes() for n in names]
old = json.loads((base.parent/'extraction/prompt.json').read_text())
changed = inputs[0]
for counts in [{'X':5,'Y':15}, {'X':8,'Y':6}]:
    token = json.dumps(json.dumps(counts))[1:-1].encode()
    if changed.count(token) != 1:
        raise ValueError('counts')
    changed = changed.replace(token,b'null')
if changed != inputs[1]:
    raise ValueError('Other differences')
for name, raw in zip(names,inputs):
    p = json.loads(raw)
    content = p['messages'][1]['content']
    old['messages'][1]['content'] = content
    if old != p:
        raise ValueError('Changed system or options')
    data = json.loads(content.split('\n\n')[1])
    rows = data['D']
    if list(data)!=['D'] or [r['total'] for r in rows]!=[20,14] or [r['complete'] for r in rows]!=[['X','Y'],['X']]:
        raise ValueError('Observations')
    split = [{'X':5,'Y':15},{'X':8,'Y':6}] if name==names[0] else [None,None]
    if [r['counts'] for r in rows]!=split:
        raise ValueError('Split')
    for area in ('all','X','Y'):
        channels = {'X','Y'} if area=='all' else {area}
        covered = all(channels <= set(r['complete']) for r in rows)
        counted = all(type(r['total'] if area=='all' else (r['counts'] or {}).get(area)) is int for r in rows)
        if key[name]['D'][area] != [covered,counted]:
            raise ValueError((name,area))
print('OK: only two counts replacements, keys verified')
if sys.argv[1:] == ['run']:
    client = web.build_opener(web.ProxyHandler({}))
    url = 'http://127.0.0.1:11434/api/'
    for name,raw in zip(names,inputs):
        with client.open(url+'tags',timeout=10) as f:
            model, = [m for m in json.load(f)['models'] if m['name']=='qwen3:14b']
        if model['digest'] != digest:
            raise SystemExit('Digest changed')
        with client.open(url+'version',timeout=10) as f:
            version = json.load(f)['version']
        with (base/(name+'.meta.json')).open('x') as out:
            print(json.dumps(dict(digest=digest,ollama=version),indent=2),file=out)
        req = web.Request(url+'chat',data=raw,headers={'Content-Type':'application/json'})
        with client.open(req,timeout=600) as f, (base/(name+'.raw.json')).open('xb') as out:
            out.write(f.read())
        print(name,'saved',flush=True)
