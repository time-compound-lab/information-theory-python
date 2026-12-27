"""第12章の演習の解答（付録A）

実行：python3 answers/ans12.py
第12章のコード（ch12.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch12.py").read_text(encoding="utf-8"))

print(f"{remainder(0b1100101, 0b1011):03b}")


good = 0
for _ in range(10000):
    body = rng.getrandbits(12)
    places = rng.sample(range(23), 4)
    hurt = sum(1 << i for i in places)
    good += repair(golay(body) ^ hurt) == body
print(good, "/ 10000")
