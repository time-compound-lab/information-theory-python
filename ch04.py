"""第4章 符号の木：短い言葉の席は、限られている

実行：python3 ch04.py
"""
from info import codes


def seats(lengths):
    """ふさぐ席の合計（クラフトの和）"""
    return sum(2 ** -l for l in lengths)


print(codes({"A": 1, "B": 2, "C": 3, "D": 3}))
print("席の合計", seats([1, 2, 3, 3]))
print("章の頭の符号", seats([1, 1, 2, 2]))


def two_readings(words):
    """二通りに読める最短の列を返す。無ければ None"""
    todo = [(a[len(b):], a)
            for a in words for b in words
            if a != b and a.startswith(b)]
    met = set()
    while todo:  # 尾と、そこまでの列
        tail, text = todo.pop(0)
        for w in words:
            if w == tail:
                return text
            if tail.startswith(w):
                new = tail[len(w):], text
            elif w.startswith(tail):
                rest = w[len(tail):]
                new = rest, text + rest
            else:
                continue
            if new[0] not in met:
                met.add(new[0])
                todo.append(new)


for words in (["0", "1", "01", "10"],
              ["0", "01", "011"],
              ["0", "10", "110", "111"],
              ["01", "1", "011", "10"]):
    print(words, "席", seats(map(len, words)),
          "→", two_readings(words))


from itertools import product


def count_good(lengths):
    pools = [[*map("".join, product("01", repeat=l))]
             for l in lengths]
    good = total = 0
    for words in product(*pools):
        total += 1
        good += (len(set(words)) == len(words)
                 and two_readings(words) is None)
    return good, total


for ls in ((1, 2, 3, 3), (2, 2, 2, 2), (1, 2, 2, 3),
           (1, 1, 3, 3), (2, 2, 2, 2, 3)):
    print(ls, "席", seats(ls), "使える符号 %d / %d"
          % count_good(ls))


from info import kl
from math import ceil, log2

ps = [0.4, 0.3, 0.2, 0.1]
ls = [ceil(-log2(p)) for p in ps]
K = seats(ls)
mean = sum(p * l for p, l in zip(ps, ls))
q = [2 ** -l / K for l in ls]
H = -sum(p * log2(p) for p in ps)
print("長さ", ls, "席の合計", K)
print(f"平均 {mean:.3f}\n= H {H:.3f}",
      f"+ 言い張りの外れ {kl(ps, q):.3f}",
      f"+ 余った席 {-log2(K):.3f}")
