"""第13章の演習の解答（付録A）

実行：python3 answers/ans13.py
第13章のコード（ch13.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch13.py").read_text(encoding="utf-8"))

def speed(band, ratio):
    return band * log2(1 + ratio) / 1e6


print("元のまま　", round(speed(20e6, 1000), 1))
print("帯域 2 倍　", round(speed(40e6, 500), 1))
print("電力 2 倍　", round(speed(20e6, 2000), 1))


n = 1
while tail(sqrt(n) / 3) > 0.001:
    n += 1
print(n, "回")


gap = price(hard, 0.01) - price(soft, 0.01)
print(round(gap, 3), " 10 log10(π/2) =",
      round(dB(pi / 2), 3))
