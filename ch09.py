"""第9章 通信路容量：全部ひっくり返す線路は、完璧な線路

実行：python3 ch09.py
"""
from math import log2
from info import entropy


def carried(px, line):
    """送り方 px、線路 line のときの I(X;Y)"""
    ys = range(len(line[0]))
    py = [sum(p * row[y] for p, row in zip(px, line))
          for y in ys]
    noise = sum(p * entropy(row)
                for p, row in zip(px, line))
    return entropy(py) - noise


def flip(p):
    return [[1 - p, p], [p, 1 - p]]


print("甲", carried([0.5, 0.5], flip(1.0)))
print("乙", carried([0.5, 0.5], flip(0.5)))
print("丙", round(carried([0.5, 0.5], flip(0.1)), 4))
print("丙で 0 を 9 割", round(
    carried([0.9, 0.1], flip(0.1)), 4))


from info import h2

for p in (0.001, 0.01, 0.05, 0.11, 0.2, 0.3, 0.5):
    print(f"{p:5.1%} ひっくり返る線路"
          f" → 容量 {1 - h2(p):.3f}")


def erase(e):
    return [[1 - e, 0, e], [0, 1 - e, e]]


for e in (0.1, 0.469, 0.5):
    print(f"{e:.1%} 消える線路 → 容量",
          round(carried([0.5, 0.5], erase(e)), 4))


def capacity(line, gap=1e-9):
    """容量と、そのときの送り方（有本・ブレイハット）"""
    px = [1 / len(line)] * len(line)
    while True:
        py = [sum(p * x for p, x in zip(px, column))
              for column in zip(*line)]
        d = [sum(a * log2(a / b)
                 for a, b in zip(row, py) if a > 0)
             for row in line]
        low = sum(p * x for p, x in zip(px, d))
        if max(d) - low < gap:
            return low, px
        px = [p * 2 ** x for p, x in zip(px, d)]
        px = [p / sum(px) for p in px]


for name, line in (("丙", flip(0.1)),
                   ("消える", erase(0.1)),
                   ("Z", [[1, 0], [0.5, 0.5]])):
    c, px = capacity(line)
    print(name, round(c, 5),
          [round(p, 3) for p in px])
print("半々に送った Z", round(
    carried([0.5, 0.5], [[1, 0], [0.5, 0.5]]), 5))
print("Z の理論値 log2(5/4) =", round(log2(5 / 4), 5))


import random

rng = random.Random(9)


def repeat_errors(times, p, tries=200000):
    bad = 0
    for _ in range(tries):
        flips = sum(rng.random() < p
                    for _ in range(times))
        bad += flips > times / 2
    return bad / tries


print("回数／速さ／まちがい")
for times in (1, 3, 5, 7, 9, 11):
    print(f"{times:3} {1 / times:7.3f}",
          f"{repeat_errors(times, 0.1):9.5f}")
