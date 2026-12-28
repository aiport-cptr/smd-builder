import json
from pathlib import Path
import sys
import urllib.request as web

base = Path(__file__).resolve().parent
digest = 'bdbd181c33f2ed1b31c972991882db3cf4d192569092138a7d29e973cd9debe8'
names = ('ft_then_tf','tf_then_ft')
key = json.loads((base/'expected.json').read_text())
inputs = [(base/(n+'.json')).read_bytes() for n in names]
old = json.loads((base.parent/'combine/control.json').read_text())
instruction = old['messages'][1]['content'].split('\n\n')[0]
fields = ('in_complete','has_integer_count')
if key[names[0]] != key[names[1]]:
    raise ValueError('Different keys')
for i,raw in enumerate(inputs):
    p = json.loads(raw)
    content = p['messages'][1]['content']
    task, data = content.split('\n\n')
    old['messages'][1]['content'] = content
    if task != instruction or raw != (json.dumps(old,ensure_ascii=False,indent=2)+'\n').encode():
        raise ValueError('Changed instructions or parameters')
    d = json.loads(data)['D']
    want = {'first':{'X':[False,True],'Y':[True,True]},
            'second':{'X':[True,False],'Y':[True,True]}}
    if i:
        want['first']['X'], want['second']['X'] = want['second']['X'],want['first']['X']
    expected_input = {w:{c:dict(zip(fields,v)) for c,v in rows.items()} for w,rows in want.items()}
    if data != json.dumps({'D':expected_input}):
        raise ValueError('Weekly flags')
    result = {c:[d['first'][c][f] and d['second'][c][f] for f in fields] for c in 'XY'}
    if json.dumps(key[names[i]],sort_keys=True) != json.dumps({'D':result},sort_keys=True):
        raise ValueError('Key')
    either = [d['first']['X'][f] or d['second']['X'][f] for f in fields]
    if result['X'] in (want['first']['X'],want['second']['X'],either):
        raise ValueError('Indistinguishable alternative')
    if not i:
        d['first']['X'],d['second']['X'] = d['second']['X'],d['first']['X']
        edited = task+'\n\n'+json.dumps({'D':d})
        p['messages'][1]['content'] = edited
        if json.dumps(p,ensure_ascii=False,indent=2).encode()+b'\n' != inputs[1]:
            raise ValueError('Full request difference')
    elif edited.encode() != content.encode():
        raise ValueError('User message difference')
print('OK: only X swapped, identical keys, X excludes first, second and OR')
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
