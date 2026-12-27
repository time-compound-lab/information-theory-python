"""第11章 ハミング符号：うそを一つ、見抜く手品

実行：python3 ch11.py
"""
def broken(word):
    """1 の立っている番号の XOR。0 なら無傷"""
    out = 0
    for place, bit in enumerate(word, 1):
        if bit:
            out ^= place
    return out


def protect(four):
    """中身 4 ビットを 3・5・6・7 番に置き、残りを決める"""
    a, b, c, d = four
    word = [0, 0, a, 0, b, c, d]
    s = broken(word)
    # 1・2・4 番で帳尻
    for i in range(3):
        word[(1 << i) - 1] = s >> i & 1
    return word


sent = protect([1, 0, 1, 1])
print(sent, "を送る。診断", broken(sent))
got = sent[:]
got[5 - 1] ^= 1  # 5 番を壊す
print(got, "が届く。診断", broken(got))


cards = [[x for x in range(16)
          if protect([x >> 3 & 1, x >> 2 & 1,
                      x >> 1 & 1, x & 1])[j]]
         for j in range(7)]
for j, card in enumerate(cards, 1):
    print(f"質問 {j}", *card)


def reveal(answers):
    """7 回の答え → （数, うそをついた質問の番号）"""
    word = answers[:]
    lie = broken(word)
    if lie:
        word[lie - 1] ^= 1
    return int("".join(map(str, (
        word[2], word[4], word[5], word[6]))), 2), lie


def play(x, lie):
    answers = [int(x in card) for card in cards]
    if lie:
        answers[lie - 1] ^= 1
    return reveal(answers)


print(all(play(x, lie) == (x, lie)
          for x in range(16) for lie in range(8)))


from itertools import combinations, product

words = [protect(f)
         for f in product((0, 1), repeat=4)]
pairwise = min(sum(a != b for a, b in zip(u, v))
               for u, v in combinations(words, 2))
lightest = min(sum(w) for w in words if any(w))
print("全部の組の最小", pairwise)
print("いちばん軽い　", lightest)


import random

rng = random.Random(11)


def blocks_lost(p, tries=100000):
    """直しきれなかったかたまりと、中身のビットの割合"""
    lost = wrong = 0
    for _ in range(tries):
        word = [int(rng.random() < p)
                for _ in range(7)]
        # 0 ばかりを送った
        s = broken(word)
        if s:
            word[s - 1] ^= 1
        lost += any(word)
        wrong += word[2] + word[4] + word[5] + word[6]
    return lost / tries, wrong / tries / 4


print("  p   実験   式   中身のビット")
for p in (0.001, 0.01, 0.05, 0.11, 0.3):
    lost, wrong = blocks_lost(p)
    f = 1 - (1 - p) ** 7 - 7 * p * (1 - p) ** 6
    print(f"{p:5} {lost:.5f} {f:.5f} {wrong:.5f}")


sent = protect([1, 0, 1, 1])
got = sent[:]
for place in (3, 6):  # 2 か所を壊す
    got[place - 1] ^= 1
s = broken(got)
print("診断：", s, "番が壊れています")
got[s - 1] ^= 1
print("直した結果", got)
print("元のもの　", sent, "違い",
      sum(a != b for a, b in zip(got, sent)), "か所")
print("もう一度診断：", broken(got))


def check8(word):
    s, odd = broken(word[:7]), sum(word) % 2
    if odd:
        return "1 か所。直せる"
    return "2 か所。直さない" if s else "無傷"


eight = protect([1, 0, 1, 1])
eight.append(sum(eight) % 2)
seen = {}
for n in (0, 1, 2):
    for places in combinations(range(8), n):
        got = eight[:]
        for q in places:
            got[q] ^= 1
        key = n, check8(got)
        seen[key] = seen.get(key, 0) + 1
for (n, says), times in seen.items():
    print(f"傷 {n} か所 → {says}（{times} 通り）")
