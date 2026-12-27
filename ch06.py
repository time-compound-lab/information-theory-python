"""第6章 算術符号：小説一冊を、物差しの上の一点にする

実行：python3 ch06.py
"""
from fractions import Fraction as F

slots = {"A": (F(0), F(1, 2)),
         "B": (F(1, 2), F(2, 3)),
         "N": (F(2, 3), F(1))}


def zoom(text):
    low, width = F(0), F(1)
    for c in text:
        a, b = slots[c]
        low += width * a
        width *= b - a
        print(f"{c} [{float(low):.6f},",
              f"{float(low + width):.6f})  幅 {width}")
    return low, width


low, width = zoom("BANANA")


def read(point, n):
    out = ""
    for _ in range(n):
        for c, (a, b) in slots.items():
            if a <= point < b:
                out += c
                point = (point - a) / (b - a)
                break
    return out


print(read(low + width / 2, 6), read(F(109, 200), 6))


import random
from math import log2
from info import Decoder, Encoder, entropy

rng = random.Random(6)
marks = [int(rng.random() < 0.05)
         for _ in range(100000)]
enc = Encoder()
for m in marks:
    enc.put(*((95, 100) if m else (0, 95)), 100)
z = enc.finish()

dec, back = Decoder(z), []
for _ in marks:
    m = int(dec.peek(100) >= 95)
    dec.take(*((95, 100) if m else (0, 95)), 100)
    back.append(m)
print("元に戻る", back == marks)
print(f"1 個あたり {8 * len(z) / len(marks):.4f} ビット",
      f"線 {entropy([0.95, 0.05]):.4f}")


from info import cross

real = [1 - sum(marks) / len(marks),
        sum(marks) / len(marks)]
print("言い張る「だめ」 実際   予想")
for q in (1, 5, 10, 30, 50):
    enc = Encoder()
    for m in marks:
        a, b = (100 - q, 100) if m else (0, 100 - q)
        enc.put(a, b, 100)
    size = 8 * len(enc.finish()) / len(marks)
    want = cross(real, [1 - q / 100, q / 100])
    print(f"{q:8} %  {size:10.4f} {want:.4f}")


def ledger():
    """256 種の回数。はじめは全部 1 回"""
    return [1] * 256


def squash(data):
    enc, seen, n = Encoder(), ledger(), 256
    for x in data:
        a = sum(seen[:x])
        enc.put(a, a + seen[x], n)
        seen[x] += 1
        n += 1
    return enc.finish()


def unsquash(z, size):
    dec, seen, n = Decoder(z), ledger(), 256
    out = bytearray()
    for _ in range(size):
        at, x, a = dec.peek(n), 0, 0
        while a + seen[x] <= at:
            a += seen[x]
            x += 1
        dec.take(a, a + seen[x], n)
        out.append(x)
        seen[x] += 1
        n += 1
    return bytes(out)


boc = open("text/bocchan.txt", "rb").read()
z = squash(boc)
print(len(boc), "→", len(z),
      "元に戻る", unsquash(z, len(boc)) == boc)
print(f"一点の位置（16 進）0.{z[:8].hex()}……",
      f"全部で {2 * len(z)} 桁")


from info import FULL, HALF


def width_without_wait(events):
    """持ち越しをしないと、区間がどこまで細くなるか"""
    lo, hi, low = 0, FULL - 1, FULL
    for i, (a, b, n) in enumerate(events):
        width = hi - lo + 1
        hi = lo + width * b // n - 1
        lo += width * a // n
        low = min(low, hi - lo + 1)
        if low < 1:
            # 幅が無くなった
            return i, low
        while hi < HALF or lo >= HALF:
            cut = HALF if lo >= HALF else 0
            lo = 2 * (lo - cut)
            hi = 2 * (hi - cut) + 1
    return None, low


# いつも真ん中
middle = [(500, 501, 1001)] * 200
print("でたらめな列", width_without_wait(
    [(95, 100, 100) if m else (0, 95, 100)
     for m in marks]))
print("真ん中を狙う列", width_without_wait(middle))


enc = Encoder()
for e in middle:
    enc.put(*e)
z = enc.finish()
dec, ok = Decoder(z), True
for a, b, n in middle:
    ok &= a <= dec.peek(n) < b
    dec.take(a, b, n)
print("持ち越しあり", ok, 8 * len(z), "ビット",
      "情報量", round(200 * log2(1001), 1))
