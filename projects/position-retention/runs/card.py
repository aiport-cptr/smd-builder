"""Experimental recipient-defined deliverable, following the first return."""
import json
import sys
from pathlib import Path

from .compare import ask


def main(folder):
    target = folder / "editor-card.json"
    if target.exists():
        raise FileExistsError(target)
    request, response = json.loads((folder / "editor-return.json").read_text())
    messages = request["messages"] + [
        dict(role="assistant", content=response["message"]["content"]),
        dict(role="user", content=(
            "Вопрос получил. Не могу отличить догадку и решить, выпускать ли ролик. "
            "Собери саму карточку из трёх коротких частей, всего до 30 слов. "
            "Первое поле — вопрос о причине, второе — вопрос об основании ответа в ролике, "
            "третье — при каком ответе выпускать и что делать иначе. Без пояснений команде.")),
    ]
    fields = ["вопрос", "основание", "решение"]
    schema = dict(type="object", required=fields, additionalProperties=False,
                  properties={k: {"type": "string"} for k in fields})
    data = json.loads(ask(messages, target, schema))
    card = " ".join(data[k] for k in fields)
    if len(card.split()) > 30:
        raise ValueError("Карточка длиннее 30 слов")
    print(card)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
