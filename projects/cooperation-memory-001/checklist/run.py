import json
from pathlib import Path
import sys
import urllib.request as web

base = Path(__file__).resolve().parent
digest = 'bdbd181c33f2ed1b31c972991882db3cf4d192569092138a7d29e973cd9debe8'
url = 'http://127.0.0.1:11434/api/'
client = web.build_opener(web.ProxyHandler({}))
names = ['protocol', 'checklist']
block = (base/'block.txt').read_text()
original = (base.parent/'pair/protocol.json').read_bytes()
inputs = [(base/(n+'.json')).read_bytes() for n in names]
diff = json.dumps(block, ensure_ascii=False)[1:-1].encode()
if inputs[1].count(diff) != 1 or inputs[1].replace(diff, b'') != inputs[0]:
    raise SystemExit('Различие входов')
if inputs[0] != original or not json.loads(inputs[1])['messages'][1]['content'].endswith(block):
    raise SystemExit('Изменена база или расположение блока')
print('OK: original protocol + block.txt')
if sys.argv[1:] == ['run']:
    for name, raw in zip(names, inputs):
        path = base/(name+'.raw.json')
        if path.exists():
            raise SystemExit('Existing run')
        with client.open(url+'tags', timeout=10) as f:
            model, = [m for m in json.load(f)['models'] if m['name']=='qwen3:14b']
        if model['digest'] != digest:
            raise SystemExit('Digest changed')
        with client.open(url+'version', timeout=10) as f:
            version = json.load(f)['version']
        req = web.Request(url+'chat', data=raw, headers={'Content-Type':'application/json'})
        with client.open(req, timeout=600) as f:
            response = f.read()
        path.write_bytes(response)
        (base/(name+'.meta.json')).write_text(json.dumps(dict(digest=digest, ollama=version), indent=2) + '\n')
        print(name, 'saved', flush=True)
