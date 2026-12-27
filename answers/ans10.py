"""第10章の演習の解答（付録A）

実行：python3 answers/ans10.py
第10章のコード（ch10.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch10.py").read_text(encoding="utf-8"))

for n in range(1200, 1901, 100):
    low, up = both_sides(n, 0.45)
    print(n, f"{low:.4f} {up:.4f}",
          "できる" if up < 0.01 else
          "できない" if low > 0.01 else "分からない")


def fair_trial(n, k):
    words = [rng.getrandbits(n)
             for _ in range(2 ** k)]
    noise = sum((rng.random() < P) << i
                for i in range(n))
    got, d = words[0] ^ noise, noise.bit_count()
    ds = [(w ^ got).bit_count() for w in words]
    if min(ds) < d:
        return True
    return rng.random() > 1 / ds.count(d)


for k, n, tries in ((2, 8, 20000), (10, 40, 1500)):
    a = sum(trial(n, k) for _ in range(tries)) / tries
    b = sum(fair_trial(n, k)
            for _ in range(tries)) / tries
    print(f"長さ {n:2}  負け {a:.3f}  くじ引き {b:.3f}")


from math import comb

real = sum(comb(100, i) for i in range(12))
bound = 2 ** (100 * h2(0.11))
print(f"本当 {real:.3g}  限り {bound:.3g}",
      f" {bound / real:.1f} 倍")
print("1 ビットあたり",
      round(log(bound / real) / log(2) / 100, 4))
