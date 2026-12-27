"""第1章 エントロピー：上手な質問は、何回で足りるか

実行：python3 ch01.py
"""
from math import log2
from info import entropy, shares

print("8 匹が同じ確率", entropy([1 / 8] * 8))
print("癖のある 4 匹", entropy([1/2, 1/4, 1/8, 1/8]))
print("公平なサイコロ", round(entropy([1 / 6] * 6), 4))
print("雨が 1 割の町", round(entropy([0.1, 0.9]), 4))
print("必ず晴れる町", entropy([1.0]) + 0)


from functools import lru_cache
from itertools import combinations


@lru_cache(None)
def best(ps):
    """全部の聞き方を試した、平均の質問回数の最小"""
    if len(ps) == 1:
        return 0
    first, rest = ps[0], range(1, len(ps))
    found = []
    for k in range(len(rest)):
        for pick in combinations(rest, k):
            yes = (first, *(ps[i] for i in pick))
            no = tuple(ps[i] for i in rest
                       if i not in pick)
            found.append(best(yes) + best(no))
    # この 1 問ぶんを足す
    return sum(ps) + min(found)


print("4 匹（癖あり）", best((1/2, 1/4, 1/8, 1/8)))
for ps in ((0.4, 0.3, 0.2, 0.1), (0.9, 0.1),
           (0.6, 0.1, 0.1, 0.1, 0.1)):
    print(ps, f"最小 {best(ps):.3f} 回",
          f"H = {entropy(ps):.3f}")


import random

rng = random.Random(1)
gap = []
for _ in range(1000):
    raw = [rng.random() ** 3 for _ in range(6)]
    ps = tuple(x / sum(raw) for x in raw)
    gap.append(best(ps) - entropy(ps))
print(f"差の最小 {min(gap):.4f}  最大 {max(gap):.4f}")


raw = open("text/bocchan.txt", "rb").read()
story = raw.decode()
p = shares(story)
top = sorted(p, key=p.get, reverse=True)
print(len(story), "文字", len(p), "種類")
print("多い順", " ".join(top[:12]))
print("どの種類も同じ割合なら", round(log2(len(p)), 2))
h = entropy(p.values())
print("実際の割合なら　　　　", round(h, 2))


for name, seq in (("文字", story), ("バイト", raw)):
    h = entropy(shares(seq).values())
    print(name, f"1 個 {h:.2f} ビット × {len(seq)} 個",
          f"= {h * len(seq) / 8:,.0f} バイト")
