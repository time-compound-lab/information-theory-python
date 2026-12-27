"""第12章 CRC と巡回符号：割り算の余りで、傷を見張る

実行：python3 ch12.py
"""
def remainder(a, g):
    """a を g で割った余り（引き算は XOR）"""
    size = g.bit_length()
    while a.bit_length() >= size:
        a ^= g << (a.bit_length() - size)
    return a


g = 0b1011
body = 0b1101
# 余りの席を 3 つ空ける
shifted = body << 3
r = remainder(shifted, g)
# 席に余りを入れる
sent = shifted ^ r
print(f"余り {r:03b}  送るもの {sent:07b}",
      " 割り切れる", remainder(sent, g) == 0)
for i in range(7):
    print(f"{i} 桁目の傷 → 余り",
          f"{remainder(sent ^ 1 << i, g):03b}")


import random

rng = random.Random(12)
g8 = 0b100000111  # x^8 + x^2 + x + 1
missed = {}
for width in (4, 8, 9, 10, 30):
    miss = 0
    for _ in range(200000):
        inner = rng.getrandbits(width - 2)
        burst = 1 | inner << 1 | 1 << (width - 1)
        miss += remainder(burst, g8) == 0
    print(f"幅 {width:2} の見逃し {miss / 200000:.5f}")
print("1/128 =", 1 / 128, " 1/256 =", 1 / 256)


import zlib
from info import crc32

boc = open("text/bocchan.txt", "rb").read()
nine = b"123456789"
print(f"{crc32(nine):08X}")
print(f"{crc32(boc):08X} {zlib.crc32(boc):08X}",
      crc32(boc) == zlib.crc32(boc))
hurt = bytearray(boc)
hurt[100000] ^= 1
print(f"1 ビット壊すと {crc32(hurt):08X}")


def steps(r, back):
    """crc32 の内側の 32 歩を、前向きか後ろ向きに"""
    for _ in range(32):
        if back:
            r = (r << 1 ^ 0x1DB710641 if r >> 31
                 else r << 1)
        else:
            r = r >> 1 ^ (0xEDB88320 if r & 1 else 0)
    return r


def patch(data, want):
    """後ろに足すと CRC が want になる 4 バイト"""
    now = crc32(data) ^ 0xFFFFFFFF
    goal = steps(want ^ 0xFFFFFFFF, back=True)
    return (now ^ goal).to_bytes(4, "little")


honest = "請求額は 1,000 円です。".encode()
forged = "請求額は 9,000 円です。".encode()
forged += patch(forged, crc32(honest))
print(f"本物 {zlib.crc32(honest):08X}")
print(f"偽物 {zlib.crc32(forged):08X}",
      "詰め物", forged[-4:].hex())
zero = boc + patch(boc, 0)
print(f"坊っちゃん＋4 バイト {zlib.crc32(zero):08X}")


from itertools import combinations

G = 0b110001110101  # 12 桁の割る数
fix = {}
for n in range(4):
    for places in combinations(range(23), n):
        hurt = sum(1 << i for i in places)
        fix[remainder(hurt, G)] = hurt
print("傷の付き方 2048 通りの、余りの種類", len(fix))


def golay(body):
    return body << 11 ^ remainder(body << 11, G)


def repair(got):
    return (got ^ fix[remainder(got, G)]) >> 11


tests = 0
for _ in range(100000):
    body = rng.getrandbits(12)
    places = rng.sample(range(23), 3)
    hurt = sum(1 << i for i in places)
    tests += repair(golay(body) ^ hurt) == body
print("3 か所の傷を直せた", tests, "/ 100000")


from math import comb


def fail(n, t, p):
    """長さ n で t か所まで直す符号が、失敗する確率"""
    return 1 - sum(
        comb(n, w) * p**w * (1 - p)**(n - w)
        for w in range(t + 1))


print("p／ハミング (7,4)／ゴレイ (23,12)")
for p in (0.001, 0.01, 0.03, 0.05, 0.08, 0.11):
    print(f"{p:5}  {fail(7, 1, p):.7f}  ",
          f"{fail(23, 3, p):.7f}")
