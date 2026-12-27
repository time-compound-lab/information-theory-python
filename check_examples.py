"""本文に手で書いた数が、本のコードの答えと合っているかを照らす。

使い方: python code/check_examples.py [本の場所]（cli.py validate が動かす）
出力の枠は pastetest.py が実際に動かして照らすので、ここでは、文と表の中の数を、
出力の枠の値か、その場の計算と比べる。
"""
import math
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "code"))
sys.dont_write_bytecode = True
from info import entropy, h2, kl  # noqa: E402

bad = []


def text(name):
    f, = (ROOT / "manuscript").glob(f"*{name}.md")
    return f.read_text(encoding="utf-8")


def near(name, phrase, book, real, tol=0.005):
    """name の本文に phrase があり、書いた数 book が計算 real と tol（割合）以内か"""
    if phrase not in text(name):
        bad.append(f"{name} に「{phrase}」が無い（本文を直したら、この検査も直す）")
    if abs(book - real) > tol * max(abs(real), 1e-12):
        bad.append(f"{name}「{phrase}」：本 {book}／計算 {real:.6g}")


def out(name, pattern):
    """name の出力の枠から、数を一つ拾う"""
    m = re.search(pattern, "\n".join(re.findall(r"^```text\n(.*?)^```", text(name), re.S | re.M)))
    if not m:
        bad.append(f"{name} の出力に {pattern} が無い")
        return float("nan")
    return float(m.group(1).replace(",", ""))


boc = (ROOT / "code/text/bocchan.txt").read_bytes()
ali = (ROOT / "code/text/alice.txt").read_bytes()
story = boc.decode()
near("ch08", "265,906 バイト", 265906, len(boc), 0)
near("ch08", "144,215 バイト", 144215, len(ali), 0)
near("ch15", "2,127,248 ビット", 2127248, 8 * len(boc), 0)
near("ch01", "1,905 種類", 1905, len(set(story)), 0)
near("ch01", "平均で 1 文字 7.46 ビットより短くは", 7.46, out("ch01", r"実際の割合なら\D*([\d.]+)"))
near("ch01", "およそ 8 万 3 千バイト", 83000, 88998 * 7.46 / 8, 0.005)

# 第3章
near("ch03", "0.875 回ぶん", 0.875, kl([1/8, 1/8, 1/4, 1/2], [1/2, 1/4, 1/8, 1/8]))
near("ch03", "1.32 ナット（1.90 ビット）", 1.90, 1.32 / math.log(2), 0.003)
near("ch03", "0.144 ビット短く", 0.144, 0.1 / math.log(2), 0.003)
near("ch03", "1 万 8 千バイトの節約", 18000, 0.144 * 1e6 / 8, 0.005)
near("ch03", "= 1.357", 1.357, entropy([.7, .1, .1, .1]), 0.001)

# 第4・5章
near("ch04", "席を 0.31 も", 0.31, 1 - out("ch04", r"席の合計 (0\.\d+)"), 0.02)
near("ch05", "線より 1 % ほど", 0.01, out("ch05", r"縮めて (\d+)") / out("ch05", r"線 (\d+)\n?") - 1, 0.2)
near("ch05", "線の 3.5 倍", 3.5, 1 / h2(.05), 0.01)
near("ch05", "1677 万行", 1677, 256**3 / 1e4, 0.001)

# 第8章（重いので、出力の枠どうしを比べる）
ours, bz = out("ch08", r"坊っちゃん .*予測係 (\d+)"), out("ch08", r"bzip2 (\d+)")
near("ch08", "さらに 8 % 近く小さい", 0.077, 1 - ours / bz, 0.02)
near("ch08", "3 分の 1 です", 1 / 3, out("ch08", r"坊っちゃんの後\D*(\d+)") / ours, 0.08)

# 第9・10章
near("ch09", "答えは、**53 %** です", 0.53, 1 - h2(.1), 0.005)
near("ch09", "1 % 壊れるだけで 8 % を失い", 0.08, h2(.01), 0.02)
near("ch10", "符号語は 35 兆個", 35, 2**45 / 1e12, 0.01)

# 第11・12章
near("ch11", "$3p^2 \\approx 0.0003$", 0.0003, 3 * .01**2 - 2 * .01**3, 0.01)
near("ch12", "$p = 0.103$", 1 - 12 / 23, h2(.103), 0.002)
near("ch12", "$2^{11}$", 2**11, sum(math.comb(23, i) for i in range(4)), 0)

# 第13章
near("ch13", "$-1.59$ dB", -1.59, 10 * math.log10(math.log(2)), 0.002)
near("ch13", "13 倍のエネルギー", 13, 10**.959 / math.log(2), 0.02)

# 第15章
used = out("ch15", r"使った回数\D*(\d+)")
near("ch15", "約 98 万", 98, used / 1e4, 0.005)
near("ch15", "約 430 万", 430, out("ch15", r"線路 (\d+) 回") / 1e4, 0.005)
near("ch15", "約 48 万", 48, out("ch15", r"縮めたもの\D*(\d+)") / 1e4, 0.01)
near("ch15", "5 回に 1 回もありません", 0.175, .93**24, 0.01)
near("ch15", "線の 1.3 倍ほど", 1.3, used / (out("ch15", r"縮めたもの\D*(\d+)") / (1 - h2(.07))), 0.02)
if used * 2 > 8 * len(boc):
    bad.append("線路を使った回数が、元のビット数の半分を超えた")

# 表紙と紹介文
yaml = (ROOT / "book.yaml").read_text(encoding="utf-8")
for s in ("演習 45 問", "全 4 部・15 章"):
    if s not in yaml:
        bad.append(f"book.yaml に「{s}」が無い")
n = sum(len(set(re.findall(r"^\*\*問 (\d+\.\d+)\*\*", f.read_text(encoding="utf-8"), re.M)))
        for f in (ROOT / "manuscript").glob("*_ch*.md"))
a = len(set(re.findall(r"^\*\*問 (\d+\.\d+)\*\*", text("appendix_a"), re.M)))
if n != 45 or a != 45:
    bad.append(f"演習の数：本文 {n}、解答 {a}")

print("\n".join("✗ " + b for b in bad) or "本文の数は、すべて合っています")
sys.exit(bool(bad))
