import json
from pathlib import Path
import sys
import urllib.request as web

base = Path(__file__).resolve().parent
digest = 'bdbd181c33f2ed1b31c972991882db3cf4d192569092138a7d29e973cd9debe8'
names = ('control','first_counts_missing')
key = json.loads((base/'expected.json').read_text())
inputs = [(base/(n+'.json')).read_bytes() for n in names]
old = json.loads((base.parent/'channels/with_breakdown.json').read_text())
fields = ('in_complete','has_integer_count')
groups = set()
for name,raw in zip(names,inputs):
    p = json.loads(raw)
    content = p['messages'][1]['content']
    old['messages'][1]['content'] = content
    if old != p:
        raise ValueError('System or settings changed')
    task, data = content.split('\n\n')
    d = json.loads(data)['D']
    want = {'first':{'X':[True,name=='control'],'Y':[False,name=='control']},
            'second':{'X':[True,True],'Y':[True,True]}}
    wanted = {w:{c:dict(zip(fields,v)) for c,v in rows.items()} for w,rows in want.items()}
    if data != json.dumps({'D':wanted}):
        raise ValueError('Weekly flags')
    result = {c:[d['first'][c][f] and d['second'][c][f] for f in fields] for c in 'XY'}
    if json.dumps(key[name],sort_keys=True) != json.dumps({'D':result},sort_keys=True):
        raise ValueError('Key')
    groups.update(map(tuple,result.values()))
    if name == 'control':
        for c in 'XY':
            d['first'][c]['has_integer_count'] = False
        edited = task+'\n\n'+json.dumps({'D':d})
        p['messages'][1]['content'] = edited
        if json.dumps(p,ensure_ascii=False,indent=2).encode()+b'\n' != inputs[1]:
            raise ValueError('Full request difference')
    elif edited.encode() != content.encode():
        raise ValueError('User message difference')
if groups != {(a,b) for a in (True,False) for b in (True,False)}:
    raise ValueError('Key combinations')
print('OK: only first.X/Y.has_integer_count changed, TT FT TF FF')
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
