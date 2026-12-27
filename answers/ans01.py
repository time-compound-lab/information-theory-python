"""第1章の演習の解答（付録A）

実行：python3 answers/ans01.py
第1章のコード（ch01.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch01.py").read_text(encoding="utf-8"))

pair = [(a, b) for a in range(6) for b in range(6)]
total = shares([a + b for a, b in pair])
print("目の組　", round(entropy([1/36] * 36), 3))
print("目の合計", round(entropy(total.values()), 3))


w = [5 if x % 10 == 0 else 1 for x in range(1, 101)]
ps = [x / sum(w) for x in w]
print("癖あり", round(entropy(ps), 3),
      " 癖なし", round(log2(100), 3))
