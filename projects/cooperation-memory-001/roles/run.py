import json
from pathlib import Path
import sys
import urllib.request as web

base = Path(__file__).resolve().parent
digest = 'bdbd181c33f2ed1b31c972991882db3cf4d192569092138a7d29e973cd9debe8'
names = ('ft_then_tf','tf_then_ft')
key = json.loads((base/'expected.json').read_text())
inputs = [(base/(n+'.json')).read_bytes() for n in names]
fields = ('in_complete','has_integer_count')

def encode(p):
    return (json.dumps(p,ensure_ascii=False,indent=2)+'\n').encode()

for i,name in enumerate(names):
    p = json.loads(inputs[i])
    task, data = p['messages'][1]['content'].split('\n\n')
    d = json.loads(data)['D']
    x = dict(in_complete=True,has_integer_count=True)
    expected = {}
    for week,b in [('first',bool(i)),('second',not i)]:
        expected[week] = {'X':x,'Y':dict(in_complete=b,has_integer_count=not b)}
    if data != json.dumps({'D':expected}):
        raise ValueError('Weekly flags')
    old = json.loads((base.parent/'swap'/(name+'.json')).read_text())
    original_task,original_data = old['messages'][1]['content'].split('\n\n')
    swapped = {w:{'X':v['Y'],'Y':v['X']} for w,v in json.loads(original_data)['D'].items()}
    old['messages'][1]['content'] = original_task+'\n\n'+json.dumps({'D':swapped})
    if encode(old) != inputs[i]:
        raise ValueError('Other changes from trial 11')
    result = {c:[d['first'][c][f] and d['second'][c][f] for f in fields] for c in 'XY'}
    if json.dumps(key[name],sort_keys=True) != json.dumps({'D':result},sort_keys=True):
        raise ValueError('Key')
    copies = [[d[w]['Y'][f] for f in fields] for w in ('first','second')]
    either = [a or b for a,b in zip(*copies)]
    if result['Y'] in copies+[either] or result != {'X':[True,True],'Y':[False,False]}:
        raise ValueError('Indistinguishable alternative')
    d['first']['Y'],d['second']['Y'] = d['second']['Y'],d['first']['Y']
    edited = task+'\n\n'+json.dumps({'D':d})
    p['messages'][1]['content'] = edited
    if edited.encode()!=json.loads(inputs[1-i])['messages'][1]['content'].encode() or encode(p)!=inputs[1-i]:
        raise ValueError('Other changes between variants')
print('OK: X/Y exchange from trial 11, only Y weeks swapped, keys and alternatives verified')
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
