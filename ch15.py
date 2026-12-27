"""第15章 端から端まで：壊れた線路で、小説を一冊送る

実行：python3 ch15.py
"""
import random
from math import log
from info import (
    Predictor, crc32, encode, expand, gossip, pack,
    solve, squeeze, unpack, wiring)

rng = random.Random(15)
N, P = 6000, 0.07
checks = wiring(N, rng)
rows = solve(checks)
free = [v for v in range(N) if v not in rows]
# 1 つに入るバイト数
ROOM = (len(free) - 32) // 8


def to_bits(data):
    source = unpack(data)
    return [next(source)
            for _ in range(8 * len(data))]


def send(data):
    """バイトの列 → 6000 ビットのかたまりの列"""
    data += bytes(-len(data) % ROOM)
    for i in range(0, len(data), ROOM):
        part = data[i:i + ROOM]
        guard = crc32(part).to_bytes(4, "big")
        yield encode(to_bits(part + guard), rows, N)


def line(word):
    """7 % ひっくり返る線路"""
    return [b ^ (rng.random() < P) for b in word]


def receive(got):
    """直して、確かめる。（バイトの列, 無事か）"""
    sure = log((1 - P) / P)
    word, _, _ = gossip(
        checks, [-sure if b else sure for b in got])
    body = [word[v] for v in free]
    data = pack(body[:8 * ROOM + 32])
    part, guard = data[:ROOM], data[ROOM:]
    want = crc32(part).to_bytes(4, "big")
    return part, want == guard


boc = open("text/bocchan.txt", "rb").read()
z = squeeze(boc, Predictor())
used = flipped = alarms = 0
arrived = b""
for word in send(z):
    got = line(word)
    used += N
    flipped += sum(a != b for a, b in zip(word, got))
    part, ok = receive(got)
    arrived += part
    alarms += not ok
story = expand(
    arrived[:len(z)], len(boc), Predictor())

print("元の文章　　　　", 8 * len(boc), "ビット")
print("縮めたもの　　　", 8 * len(z), "ビット")
print("線路を使った回数", used, "回")
print("壊れたビット　　", flipped, "個")
print("見張りの警報　　", alarms, "回")
print("一字も違わないか", story == boc)
top = story.decode()[:30]
print(top.replace("\n", "")[:22])


def damaged(data):
    """そのまま線路に通したバイトの列"""
    return pack(line(to_bits(data)))


raw = damaged(boc)
sizes = [len(ch.encode()) for ch in boc.decode()]
at = safe = 0
for size in sizes:
    safe += raw[at:at + size] == boc[at:at + size]
    at += size
print(f"そのまま送る：無事な文字 {safe / len(sizes):.1%}")

hurt = expand(damaged(z), 3000, Predictor())
same = next(i for i in range(3000)
            if hurt[i] != boc[i])
print(f"縮めただけで送る：無事なのは先頭 {same} バイト")
blocks = -(-len(boc) // ROOM)
print(f"縮めずに守る：線路 {blocks * N} 回")


from info import h2

C = 1 - h2(P)
print(f"容量 {C:.3f}")
floor = 8 * len(z) / C
print(f"縮めた長さを運ぶのに要る回数 {floor:.0f}")
print(f"実際の回数 {used}　線の {used / floor:.2f} 倍")
