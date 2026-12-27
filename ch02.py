"""第2章 相互情報量：隣の文字は、何ビット教えてくれるか

実行：python3 ch02.py
"""
from info import entropy

table = {("雨", "傘"): 0.24, ("雨", "なし"): 0.06,
         ("晴れ", "傘"): 0.07, ("晴れ", "なし"): 0.63}


def margin(joint, i):
    """表の合計の欄（i=0 で行、i=1 で列）"""
    out = {}
    for pair, p in joint.items():
        out[pair[i]] = out.get(pair[i], 0) + p
    return out


def H(joint):
    return entropy(joint.values())


hx, hy = H(margin(table, 0)), H(margin(table, 1))
left = 0
for y, py in margin(table, 1).items():
    row = [p / py for (_, b), p in table.items()
           if b == y]
    left += py * entropy(row)
print(f"H(X) = {hx:.3f}  H(X|Y) = {left:.3f}")
print(f"I(X;Y) = {hx - left:.3f} ビット")


import re
from info import shares

alice = open("text/alice.txt").read()
alice = alice.lower()
alice = re.sub("[^a-z]+", " ", alice)


def mutual(xs, ys):
    """二つの並びの、見かけの相互情報量"""
    both = [*zip(xs, ys)]
    return (entropy(shares(xs).values())
            + entropy(shares(ys).values())
            - entropy(shares(both).values()))


h1 = entropy(shares(alice).values())
print(len(alice), "文字  1 文字", round(h1, 3), "ビット")
for d in (1, 2, 3, 5, 10, 20, 50, 100, 1000):
    seen = mutual(alice, alice[d:])
    print(f"{d:5} 文字先  {seen:.4f}")


import random

rng = random.Random(2)
print("個数／見かけの I／予想の式")
for n in (100, 1000, 10000, 100000):
    xs = rng.choices(range(27), k=n)
    ys = rng.choices(range(27), k=n)
    guess = 26 * 26 / (2 * n * 0.6931)
    print(f"{n:7} {mutual(xs, ys):9.4f} {guess:9.4f}")


def floor(xs, ys, times=5):
    """並べ替えても残る、見かけの分（平均）"""
    total = 0
    for _ in range(times):
        total += mutual(xs, rng.sample(ys, len(ys)))
    return total / times


print("離れ／見かけの量／偶然の分／差")
for d in (1, 2, 5, 10, 20, 50, 1000):
    ys = alice[d:]
    seen = mutual(alice, ys)
    by_luck = floor(alice, ys)
    print(f"{d:5} {seen:8.4f} {by_luck:8.4f}",
          f"{seen - by_luck:8.4f}")


def kind(c):
    if c == " ":
        return "空白"
    return "母音" if c in "aeiou" else "子音"


prev, now = alice, alice[1:]
rough = [kind(c) for c in prev]
seen_all = mutual(prev, now)
left_over = mutual(rough, now)
print(f"{seen_all:.4f} 直前の文字そのまま")
print(f"{left_over:.4f} 3 種に加工して")
print(f"{1 - left_over / seen_all:.0%} が、加工で消えた")
