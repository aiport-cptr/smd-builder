"""One explicit return from the recipient, after the initial comparison."""
import json
import sys
from pathlib import Path

from .compare import ask

RETURN = (
    "Возврат от ведущего. Мне пришла только фраза о станке. По ней я не могу проверить, "
    "понял ли зритель причину из ролика или угадал. Передай в поле продукт саму инструкцию "
    "ведущему до 30 слов. Нужны вопрос зрителю, способ отличить догадку и решение по выпуску. "
    "Не добавляй новых целей и фактов."
)


def main(folder):
    source = folder / "editor-B-2.json"
    target = folder / "editor-return.json"
    if target.exists():
        raise FileExistsError(target)
    request, response = json.loads(source.read_text())
    messages = request["messages"] + [
        dict(role="assistant", content=response["message"]["content"]),
        dict(role="user", content=RETURN),
    ]
    ask(messages, target)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
