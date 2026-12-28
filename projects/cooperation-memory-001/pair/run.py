import json
from pathlib import Path
import sys
import urllib.request as web

base = Path(__file__).resolve().parent
digest = 'bdbd181c33f2ed1b31c972991882db3cf4d192569092138a7d29e973cd9debe8'
url = 'http://127.0.0.1:11434/api/'
client = web.build_opener(web.ProxyHandler({}))
task, = [s[2:] for s in (base.parent/'PROJECT.md').read_text().splitlines() if s.startswith('> Для A,')]
common = task + '\n\n' + (base.parent/'cases.json').read_text()
block = (base/'norm.txt').read_text()
names = ['summary', 'protocol']

def request(system, content):
    return dict(model='qwen3:14b', stream=False, think=False, keep_alive=0,
                options=dict(temperature=0, seed=17, num_ctx=8192, num_predict=3200),
                messages=[dict(role='system', content=system), dict(role='user', content=content)])

def encode(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + '\n'

if sys.argv[1:] == ['prepare']:
    from shared.position import system_prompt
    system = system_prompt('Ты получатель задания. Ответь по-русски. Отдели позицию для команды от объяснения для заказчика. В конце дай один JSON в блоке с пометкой json.')
    for name, content in zip(names, [common, common + block]):
        (base/(name+'.json')).write_text(encode(request(system, content)))

inputs = [(base/(n+'.json')).read_bytes() for n in names]
diff = json.dumps(block, ensure_ascii=False)[1:-1].encode()
if inputs[1].count(diff) != 1 or inputs[1].replace(diff, b'') != inputs[0]:
    raise SystemExit('Различие входов')
for raw, content in zip(inputs, [common, common + block]):
    if json.loads(raw) != request(json.loads(inputs[0])['messages'][0]['content'], content):
        raise SystemExit('Неверные условия')
print('OK: only norm.txt')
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
        (base/(name+'.meta.json')).write_text(encode(dict(digest=digest, ollama=version)))
        print(name, 'saved', flush=True)
