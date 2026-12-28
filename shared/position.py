"""Supply the same position protocol to models that cannot read AGENTS.md."""
from pathlib import Path

PROTOCOL = Path(__file__).with_name("protocols") / "position.md"


def system_prompt(instructions: str) -> str:
    return instructions.rstrip() + "\n\n" + PROTOCOL.read_text(encoding="utf-8").strip()


def handoff(instructions: str) -> dict:
    """Ollama chat arguments for a separate team record and deliverable."""
    fields = ["И", "Ко", "Кв", "П", "расхождение", "решение", "продукт"]
    prompt = system_prompt(instructions) + """

Заполни И, Ко, Кв и П по одному короткому предложению. В поле «расхождение» укажи конфликт или пробел, в «решение» — что меняешь с учётом фактов. В «продукт» положи только готовый результат для адресата. Адресат получит одно это поле. Проверь, что он сможет выполнить задачу без остальных полей. Если ему нужна проверка, включи её в продукт."""
    return dict(messages=[dict(role="system", content=prompt)],
                format=dict(type="object", required=fields, additionalProperties=False,
                            properties={k: {"type": "string", "minLength": 1} for k in fields}))
