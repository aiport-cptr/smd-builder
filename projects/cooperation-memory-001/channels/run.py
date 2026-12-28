import json
from pathlib import Path
import sys
import urllib.request as web

base = Path(__file__).resolve().parent
digest = 'bdbd181c33f2ed1b31c972991882db3cf4d192569092138a7d29e973cd9debe8'
names = ('with_breakdown', 'without_breakdown')
key = json.loads((base/'expected.json').read_text())
inputs = [(base/(n+'.json')).read_bytes() for n in names]
split = {'X':8, 'Y':6}
token = json.dumps(split)
encoded = json.dumps(token)[1:-1].encode()
if inputs[0].count(encoded)!=1 or inputs[0].replace(encoded,b'null')!=inputs[1]:
    raise ValueError('Full request difference')
messages = [json.loads(raw)['messages'][1]['content'] for raw in inputs]
if messages[0].count(token)!=1 or messages[0].replace(token,'null').encode()!=messages[1].encode():
    raise ValueError('User message difference')
for name, raw, content in zip(names,inputs,messages):
    original = json.loads((base.parent/'week'/(name+'.json')).read_text())
    if original['messages'][1]['content'].split('\n\n',1)[1] != content.split('\n\n',1)[1]:
        raise ValueError('Week changed')
    original['messages'][1]['content'] = content
    if original != json.loads(raw):
        raise ValueError('System or settings changed')
    row = dict(complete=['X'],total=14,counts=split if name==names[0] else None)
    if content.split('\n\n',1)[1] != json.dumps({'D':row}):
        raise ValueError('Unexpected observation')
    counts = row['counts']
    computed = {c:[c in row['complete'], isinstance(counts,dict) and type(counts.get(c)) is int]
                for c in ('X','Y')}
    if json.dumps(key[name],sort_keys=True) != json.dumps({'D':computed},sort_keys=True):
        raise ValueError('Key')
pairs = {tuple(pair) for name in names for pair in key[name]['D'].values()}
if pairs != {(a,b) for a in (True,False) for b in (True,False)}:
    raise ValueError('Missing combination')
print('OK: one counts replacement, same observations, TT FT TF FF')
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
