"""Check the experiment design and output shape. Meaning requires human review."""
import json
import sys
from pathlib import Path

from shared.position import handoff, system_prompt
from .compare import CASES


def require(condition, path):
    if not condition:
        raise ValueError(f"Нарушены условия опыта в {path}")


def check(folder, structured=None):
    for case, (role, task, feedback) in CASES.items():
        previous = {}
        for step, text in enumerate((task, feedback), 1):
            controls = []
            for variant in ("ABC" if structured else "AB"):
                path = (structured if variant == "C" else folder) / f"{case}-{variant}-{step}.json"
                request, response = json.loads(path.read_text())
                history = request.pop("messages")
                schema = request.pop("format")
                controls.append(request)
                if variant == "A":
                    base = history[0]["content"]
                    require(role in base and "Квалификация" not in base, path)
                    original_schema = schema
                    initial = history[:1]
                elif variant == "B":
                    require(schema == original_schema, path)
                    initial = [dict(role="system", content=system_prompt(base))]
                else:
                    config = handoff(f"Ты {role}. Пиши кратко по-русски.")
                    require(schema == config["format"], path)
                    initial = config["messages"]
                expected = previous.get(variant, initial)
                require(history == expected + [{"role": "user", "content": text}], path)
                require(response["done_reason"] == "stop", path)
                answer = response["message"]["content"]
                data = json.loads(answer)
                require(set(data) == set(schema["required"]) and all(v.strip() for v in data.values()), path)
                previous[variant] = history + [dict(role="assistant", content=answer)]
                print(path.stem, len(data["продукт"].split()), "слов", data["продукт"])
            require(all(c == controls[0] for c in controls), case)


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))
