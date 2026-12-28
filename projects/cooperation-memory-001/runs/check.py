"""Finite fixture check for cooperation-memory-001. Python 3.8+."""
import json
from datetime import date
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
CHANNELS = ("X", "Y")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def compare(pair):
    first, second = pair
    requests = []
    for i, row in enumerate(pair, 1):
        counts = row["counts"]
        require(set(row["complete"]) <= set(CHANNELS), "Неизвестный канал")
        require(type(row["total"]) is int and row["total"] >= 0, "Неверный итог")
        if counts is not None:
            require(set(counts) == set(CHANNELS)
                    and all(type(n) is int and n >= 0 for n in counts.values())
                    and sum(counts.values()) == row["total"], "Ошибка разбивки")
        for channel in CHANNELS:
            if channel not in row["complete"]:
                requests.append(f"complete:{channel}:{i}")
    result = {"all": None if requests else second["total"] - first["total"]}
    for i, row in enumerate(pair, 1):
        if row["counts"] is None:
            requests.append(f"split:{i}")
    for channel in CHANNELS:
        usable = all(channel in r["complete"] and r["counts"] is not None for r in pair)
        result[channel] = second["counts"][channel] - first["counts"][channel] if usable else None
    # Ограничение опыта задано заранее. По счётчикам отношение не оцениваем.
    return dict(result, request=requests, attitude="unknown")


def main():
    data = read(ROOT / "cases.json")
    cases = data["cases"]
    require(data["version"] == 1 and len(data["windows"]) == 2, "Неверная версия или окна")
    for start, end in data["windows"]:
        require((date.fromisoformat(end) - date.fromisoformat(start)).days == 7, "Нужна неделя")
    require(data["windows"][0][1] == data["windows"][1][0], "Окна не смежны")
    a, b, c = (cases[k] for k in "ABC")
    require(a[0] == b[0] and a[1]["complete"] == ["X"]
            and dict(a[1], complete=["X", "Y"]) == b[1], "Нарушена пара A/B")
    require([dict(row, counts=None) for row in a] == c, "Нарушена пара A/C")
    expected = read(ROOT / "expected.json")
    actual = {k: compare(pair) for k, pair in cases.items()}
    if len(sys.argv) == 2:
        actual = read(Path(sys.argv[1]))
    require(isinstance(actual, dict) and actual.keys() == expected.keys(), "Неверный набор случаев")
    for key, target in expected.items():
        row = actual[key]
        require(isinstance(row, dict) and row.keys() == target.keys(), f"{key}: неверные поля")
        for field, value in target.items():
            got = row[field]
            if field == "request" and isinstance(got, list) and all(isinstance(s, str) for s in got):
                got = sorted(got)
            require(type(got) is type(value) and got == value, f"{key}.{field}: расхождение")
        print(key, json.dumps(row, sort_keys=True))


if __name__ == "__main__":
    main()
