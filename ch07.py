"""第7章 LZ77：自作の圧縮を、本物の zlib に読ませる

実行：python3 ch07.py
"""
def parse(data, tries=64, window=32768):
    """バイトの列 → そのままの数か（長さ, 距離）の列"""
    places, out, i = {}, [], 0
    while i < len(data):
        best, where = 0, 0
        spots = places.get(data[i:i + 3], [])
        for j in reversed(spots[-tries:]):
            if i - j > window:
                break
            n = 3
            while (n < 258 and i + n < len(data)
                   and data[j + n] == data[i + n]):
                n += 1
            if n > best:
                best, where = n, j
        if best:
            out.append((best, i - where))
        else:
            out.append(data[i])
            best = 1
        end = i + best
        for i in range(i, min(end, len(data) - 2)):
            key = data[i:i + 3]
            places.setdefault(key, []).append(i)
        i = end
    return out


def replay(tokens):
    out = bytearray()
    for t in tokens:
        if isinstance(t, int):
            out.append(t)
        else:
            for _ in range(t[0]):
                out.append(out[-t[1]])
    return bytes(out)


print(parse(b"ABCABCABCX"))
boc = open("text/bocchan.txt", "rb").read()
tokens = parse(boc)
copies = [t[0] for t in tokens
          if not isinstance(t, int)]
print(len(boc), "バイト →", len(tokens), "個")
print("うち写し", len(copies), "回、平均",
      round(sum(copies) / len(copies), 1),
      "バイト。元に戻る", replay(tokens) == boc)


def bands(first, extras):
    """番号ごとの（始まりの値, 端数のビット数）"""
    out = []
    for e in extras:
        out.append((first, e))
        first += 1 << e
    return out


four = [e for e in range(1, 6) for _ in range(4)]
SIZES = bands(3, [0] * 8 + four)
SIZES[28:] = [(258, 0)]
two = [e for e in range(1, 14) for _ in range(2)]
GAPS = bands(1, [0] * 4 + two)


def split(table, value):
    """値 → 番号、端数、端数のビット数"""
    i = max(i for i, (a, _) in enumerate(table)
            if a <= value)
    return i, value - table[i][0], table[i][1]


def fixed(s):
    """固定の表：記号 → 符号語の値と長さ（RFC 1951）"""
    if s < 144:
        return 48 + s, 8
    if s < 256:
        return 400 + s - 144, 9
    if s < 280:
        return s - 256, 7
    return 192 + s - 280, 8


print("長さ 100 は", split(SIZES, 100))
print("距離 5000 は", split(GAPS, 5000))


def deflate(tokens):
    bits = []

    def low(value, n):  # 下の桁から
        bits.extend(value >> i & 1 for i in range(n))

    def high(value, n):  # 上の桁から
        bits.extend(value >> i & 1
                    for i in range(n - 1, -1, -1))

    low(1, 1)  # 最後の塊
    low(1, 2)  # 固定の表を使う
    for t in tokens:
        if isinstance(t, int):
            high(*fixed(t))
            continue
        i, rest, n = split(SIZES, t[0])
        high(*fixed(257 + i))
        low(rest, n)
        i, rest, n = split(GAPS, t[1])
        high(i, 5)
        low(rest, n)
    high(*fixed(256))  # 終わりの印
    out = bytearray()
    for i in range(0, len(bits), 8):
        byte = enumerate(bits[i:i + 8])
        out.append(sum(b << k for k, b in byte))
    return bytes(out)


import zlib

z = deflate(tokens)
print("自作", len(z), "バイト。zlib が戻した結果は",
      zlib.decompress(z, -15) == boc)


def tool(data, strategy):
    c = zlib.compressobj(
        9, zlib.DEFLATED, -15, 9, strategy)
    return len(c.compress(data) + c.flush())


ali = open("text/alice.txt", "rb").read()
for name, data in (("坊っちゃん", boc), ("アリス", ali)):
    mine = [len(deflate(parse(data, t)))
            for t in (4, 64, 1000)]
    print(name, "4・64・1000 か所：", *mine)
    print("  zlib 固定の表",
          tool(data, zlib.Z_FIXED),
          " ファイルごとの表",
          tool(data, zlib.Z_DEFAULT_STRATEGY))


import gzip

head = bytes([0x1f, 0x8b, 8, 0, 0, 0, 0, 0, 0, 255])
tail = (zlib.crc32(boc).to_bytes(4, "little")
        + len(boc).to_bytes(4, "little"))
with open("bocchan.txt.gz", "wb") as f:
    f.write(head + z + tail)
with gzip.open("bocchan.txt.gz") as f:
    print("gzip で開くと", f.read() == boc)


import random

once = zlib.compress(boc, 9)
twice = zlib.compress(once, 9)
rng = random.Random(7)
noise = rng.randbytes(len(boc))
print("1 回目", len(once), " 2 回目", len(twice))
print("でたらめ", len(noise), "→",
      len(zlib.compress(noise, 9)))
