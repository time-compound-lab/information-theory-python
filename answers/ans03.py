"""第3章の演習の解答（付録A）

実行：python3 answers/ans03.py
第3章のコード（ch03.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch03.py").read_text(encoding="utf-8"))

from info import cross

for name, p, q in (
        ("いつも 0.3", [.3, .7], [.3, .7]),
        ("いつも 0.5", [.3, .7], [.5, .5]),
        ("0.01/0.99 ", [.9, .1], [.99, .01]),
        ("0.1/0.9   ", [.9, .1], [.9, .1])):
    print(name, round(cross(p, q), 3))


print(" k  small=0.01  small=1")
for k in (1, 7):
    seen = Counter(pairs(train, k))
    print(f"{k:2} {loss(fresh, k, seen):8.3f}",
          f"{loss(fresh, k, seen, 1):10.3f}")


loaded = [0.15] * 5 + [0.25]
print("予想", round(10 / kl(loaded, fair)), "回")
runs = [rolls_needed(loaded)[0] for _ in range(300)]
print("実験", round(sum(runs) / len(runs)), "回")
