"""第14章の演習の解答（付録A）

実行：python3 answers/ans14.py
第14章のコード（ch14.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch14.py").read_text(encoding="utf-8"))

def message(*L):
    x = 1.0
    for l in L:
        x *= tanh(l / 2)
    return 2 * atanh(x)


from math import atanh, tanh

print(message(3, 3, 3, 3, 0),
      round(message(3, 3, 3, 3, -3), 3))


def settles48(e):
    x = e
    for _ in range(5000):
        x = e * (1 - (1 - x) ** 7) ** 3
    return x < 1e-9


lo, hi = 0.3, 0.6
for _ in range(30):
    mid = (lo + hi) / 2
    lo, hi = ((mid, hi) if settles48(mid)
              else (lo, mid))
print(f"{lo:.4f}")


import inspect

text = inspect.getsource(gossip)
text = text.replace("(L[v] - m)", "L[v]")
spoiled = {"atanh": atanh, "tanh": tanh}
exec(text, spoiled)
bad = 0
for _ in range(20):
    got, _, _ = spoiled["gossip"](
        large, receive([0] * 6000, 0.07))
    bad += any(got)
print("20 回のうち失敗", bad)
