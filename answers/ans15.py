"""第15章の演習の解答（付録A）

実行：python3 answers/ans15.py
第15章のコード（ch15.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch15.py").read_text(encoding="utf-8"))

P = 0.08
alarms = []
for i, word in enumerate(send(z)):
    _, ok = receive(line(word))
    if not ok:
        alarms.append(i)
total = i + 1
print(total, "個のうち警報", len(alarms), "回")
print("最初の警報は", alarms[0] + 1, "個目")


f = len(alarms) / total
print(f"失敗 {f:.2f}  →  {1 / (1 - f):.2f} 倍")
