"""第8章 予測で縮める：65 行で、xz と bzip2 を抜く

実行：python3 ch08.py
"""
import bz2
import lzma
import zlib

boc = open("text/bocchan.txt", "rb").read()
ali = open("text/alice.txt", "rb").read()
STRONG = 9 | lzma.PRESET_EXTREME


def rivals(data):
    """標準の道具で、それぞれいちばん強く縮める"""
    return {
        "zlib": len(zlib.compress(data, 9)),
        "xz": len(lzma.compress(data, preset=STRONG)),
        "bzip2": len(bz2.compress(data, 9))}


print("元の大きさ", len(boc))
for tool, size in rivals(boc).items():
    print(tool, size)


from math import log2


def alone(data, k):
    """直前 k バイトだけを見る係 1 人の成績（バイト）"""
    memory, bits = {}, 0
    for i, byte in enumerate(data):
        seen = data[max(0, i - k):i]
        page = memory.setdefault(seen, {})
        node = 1
        for j in range(7, -1, -1):
            bit = byte >> j & 1
            p, n = page.get(node, (0.5, 1.5))
            bits -= log2(p if bit else 1 - p)
            # 答えに近づける
            p += (bit - p) / n
            p = min(max(p, 1 / 4096), 4095 / 4096)
            page[node] = p, min(n + 1, 255)
            node = 2 * node + bit
    return round(bits / 8)


print("k／坊っちゃん／アリス")
for k in (0, 1, 2, 3, 4, 6, 9):
    print(f"{k:2} {alone(boc, k):11,}",
          f"{alone(ali, k):7,}")


from info import Predictor


def costs(data, model):
    """1 バイトごとに払った長さ（ビット）"""
    out = []
    for byte in data:
        bits = 0
        for j in range(7, -1, -1):
            bit = byte >> j & 1
            p = model.guess()
            bits -= log2(p if bit else 1 - p)
            model.learn(bit)
        out.append(bits)
    return out


soseki, carroll = Predictor(), Predictor()
c_boc, c_ali = costs(boc, soseki), costs(ali, carroll)
for name, data, c in (("坊っちゃん", boc, c_boc),
                      ("アリス", ali, c_ali)):
    print(name, *rivals(data).values(),
          "→ 予測係", round(sum(c) / 8))


from info import expand, squeeze

for name, data in (("坊っちゃん", boc), ("アリス", ali)):
    z = squeeze(data, Predictor())
    back = expand(z, len(data), Predictor())
    print(name, len(z), "元に戻る：", back == data)


story = boc.decode()
paid, at = [], 0
# 1 文字ぶんのバイトを合計
for ch in story:
    size = len(ch.encode())
    paid.append(sum(c_boc[at:at + size]))
    at += size

found = [i for i in range(len(story))
         if story.startswith("赤シャツ", i)]
print(len(found), "回")
for nth in (1, 2, 3, 10, 168):
    i = found[nth - 1]
    four = paid[i:i + 4]
    print(f"{nth:3} 回目 {sum(four):5.1f} ビット",
          *[round(x, 1) for x in four])


import random
from copy import deepcopy

dice = random.Random(1948)
coin = dice.randbytes(400)
print(coin[:12].hex(" "), "…")
text = expand(coin, 700, deepcopy(soseki))
text = text.decode("utf-8", "ignore")
text = text.replace("\n", "")
for i in range(0, 198, 22):
    print(text[i:i + 22])


def after(reader, data):
    c = costs(data, deepcopy(reader))
    return round(sum(c) / 8)


print("係／坊っちゃん／アリス")
print("まっさらな係　　", round(sum(c_boc) / 8),
      "", round(sum(c_ali) / 8))
print("坊っちゃんの後　", after(soseki, boc),
      "", after(soseki, ali))
print("アリスの後　　　", after(carroll, boc),
      "", after(carroll, ali))
print("覚えた頁の数　　", len(soseki.memory),
      len(carroll.memory))


dice = random.Random(7)
noise = dice.randbytes(20000)
z = squeeze(noise, Predictor())
print(len(noise), "→", len(z))


import re

plain = ali.decode().lower()
plain = re.sub("[^a-z]+", " ", plain).encode()
print(f"元のまま　　 {sum(c_ali) / len(ali):.2f}",
      "ビット／文字")
c = costs(plain, Predictor())
print(f"27 種に直すと {sum(c) / len(plain):.2f}",
      "ビット／文字")


z = bytearray(squeeze(boc[:30000], Predictor()))
z[1000] ^= 1  # 1 ビットだけ裏返す
back = expand(bytes(z), 30000, Predictor())
same = next(i for i in range(30000)
            if back[i] != boc[i])
print(len(z), "バイト中の 1 ビットで、壊れ始めは", same)
part = back[same - 45:same + 90]
part = part.decode("utf-8", "ignore")
print(part[:22])
print(part[22:])
