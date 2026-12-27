"""第11章の演習の解答（付録A）

実行：python3 answers/ans11.py
第11章のコード（ch11.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch11.py").read_text(encoding="utf-8"))

def most(chosen, left):
    """left から、互いに 3 か所以上違う列を最大限に選ぶ"""
    best = chosen
    for i, x in enumerate(left):
        if len(chosen) + len(left) - i <= len(best):
            break
        far = [y for y in left[i + 1:]
               if (x ^ y).bit_count() >= 3]
        found = most(chosen + [x], far)
        best = max(best, found, key=len)
    return best


start = [y for y in range(64) if y.bit_count() >= 3]
print(len(most([0], start)), "個")


for n, k in ((7, 4), (15, 11)):
    p = 0.01
    good = (1 - p) ** n + n * p * (1 - p) ** (n - 1)
    blocks = -(-1000 // k)
    print(f"({n}, {k})  速さ {k / n:.2f}",
          f" 全部無事 {good ** blocks:.3f}")
