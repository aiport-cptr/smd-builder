import json
from pathlib import Path
import sys
import urllib.request as web

base = Path(__file__).resolve().parent
digest = 'bdbd181c33f2ed1b31c972991882db3cf4d192569092138a7d29e973cd9debe8'
raw = (base/'prompt.json').read_bytes()
prompt = json.loads(raw)
opts = prompt['options']
if (prompt['model'], prompt['think'], opts['temperature'], opts['seed'],
    [m['role'] for m in prompt['messages']]) != ('qwen3:14b', False, 0, 17, ['system','user']):
    raise SystemExit('Unexpected conditions')
if sys.argv[1:] == ['run']:
    client = web.build_opener(web.ProxyHandler({}))
    url = 'http://127.0.0.1:11434/api/'
    with client.open(url+'tags', timeout=10) as f:
        model, = [m for m in json.load(f)['models'] if m['name']==prompt['model']]
    if model['digest'] != digest:
        raise SystemExit('Digest changed')
    with client.open(url+'version', timeout=10) as f:
        version = json.load(f)['version']
    with (base/'meta.json').open('x') as out:
        print(json.dumps(dict(digest=digest, ollama=version), indent=2), file=out)
    req = web.Request(url+'chat', data=raw, headers={'Content-Type':'application/json'})
    with client.open(req, timeout=600) as f, (base/'raw.json').open('xb') as out:
        out.write(f.read())
