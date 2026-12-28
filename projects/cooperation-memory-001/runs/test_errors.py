"""Run from any directory. Deliberately corrupt one answer at a time."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "answer.json"
    for case, field, wrong in [
        ("A", "all", -4), ("B", "all", None), ("C", "X", 3),
        ("B", "attitude", "declined"), ("A", "request", []),
    ]:
        answer = json.loads((root / "expected.json").read_text(encoding="utf-8"))
        answer[case][field] = wrong
        path.write_text(json.dumps(answer), encoding="utf-8")
        run = subprocess.run([sys.executable, str(root / "runs/check.py"), str(path)],
                             capture_output=True, text=True)
        if run.returncode != 1 or not run.stderr.startswith(f"{case}.{field}:"):
            raise SystemExit(f"Ошибка контроля {case}.{field}: {run.stderr}")
        print(f"Отклонено: {case}.{field}")
