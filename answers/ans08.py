"""第8章の演習の解答（付録A）

実行：python3 answers/ans08.py
第8章のコード（ch08.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch08.py").read_text(encoding="utf-8"))

for name, data in (
        ("info.py", open("info.py", "rb").read()),
        ("縮め済み", zlib.compress(boc[:60000], 9))):
    print(name, len(data), *rivals(data).values(),
          "→",
          round(sum(costs(data, Predictor())) / 8))


mixed = list(story)
random.Random(8).shuffle(mixed)
mixed = "".join(mixed).encode()
print("0 バイトの係", alone(boc, 0), "→",
      alone(mixed, 0))
print("七人の予測係", round(sum(c_boc) / 8), "→",
      round(sum(costs(mixed, Predictor())) / 8))


class One(dict):
    def setdefault(self, key, first):
        return super().setdefault("全部", first)


flat = Predictor()
flat.trust = One()
print(round(sum(costs(boc, flat)) / 8))
