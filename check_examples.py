"""本文に手で書いた数が、本のコードの答えと合っているかを照らす。

使い方: python code/check_examples.py [本の場所]（cli.py validate が動かす）
出力の枠は pastetest.py が実際に動かして照らすので、ここでは、文と表の中の数を、
出力の枠の値か、その場の計算と比べる。
"""
import functools
import itertools
import math
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "code"))
sys.dont_write_bytecode = True
from info import Predictor, entropy, h2, kl, squeeze  # noqa: E402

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

db = lambda x: 10 * math.log10(x)
near("ch13", "この点から線まで、横に 8 dB 近く", 8, 9.59 - db(3 / 2), 0.03)   # 速さ 1 の限りは (2^2 - 1)/2
near("ch13", "横に 7.8 dB", 7.8, 9.59 - db(3 / 2), 0.005)
near("ch13", "速さは 1 なので、限りは 1.76 dB", 1.76, db(3 / 2), 0.002)
near("ch13", "11 dB", 11, 9.59 - db(math.log(2)), 0.02)
near("ch14", "第13章で 8 dB 近くあった隙間", 8, 9.59 - db(3 / 2), 0.03)

# 第14章：手で追う例（14.3 節）
near("ch14", "= 0.74", 0.74, .9 * .8 + .1 * .2, 1e-9)
near("ch14", "差は 0.48", 0.48, math.tanh(math.log(9) / 2) * math.tanh(math.log(4) / 2), 1e-9)
L0 = math.log(9)
note = 2 * math.atanh(math.tanh(L0 / 2) ** 2)
near("ch14", "-\\ln 9 = -2.20", 2.20, L0, 0.002)
near("ch14", "= +1.52", 1.52, note, 0.003)
near("ch14", "= +0.84", 0.84, 2 * note - L0, 0.006)
near("ch14", "$-0.68$", -0.68, note - L0, 0.002)
near("ch14", "2.20 - 1.52 = +0.68", 0.68, L0 - note, 0.002)


def heal_counts():
    """図14-1 に書いた「まちがい」の数が、絵のますの違いと合うか（直り終わった 4 枚目を手本にする）"""
    svg = (ROOT / "images/fig14_heal.svg").read_text(encoding="utf-8")
    said = [int(n) for n in re.findall(r"まちがい (\d+)", svg)]
    cells = [(float(x), float(y)) for x, y, c in re.findall(
        r'<rect x="([\d.]+)" y="([\d.]+)"[^>]*?fill="(#\w+)"', svg) if c.lower() != "#ffffff"]
    pics = [{(round((x - 20 - i % 2 * 540) / 6.9), round((y - 14 - i // 2 * 345) / 6.9)) for x, y in cells
             if 0 <= x - 20 - i % 2 * 540 < 518 and 0 <= y - 14 - i // 2 * 345 < 276.5} for i in range(4)]
    real = [len(p ^ pics[3]) for p in pics]
    if said != real:
        bad.append(f"図14-1 の「まちがい」{said} が、絵のますの違い {real} と合わない")


def shortest_claim():
    """two_readings の説明が「最短」と言うなら、いつも最短か（小さい符号を全部、総当たりと比べる）"""
    import itertools
    src = text("ch04")
    fn = re.search(r"^def two_readings.*?(?=^\n\n)", src, re.S | re.M).group(0)
    if "最短" not in fn:
        return
    ns = {}
    exec(fn, ns)
    w = ["".join(b) for n in (1, 2, 3, 4) for b in itertools.product("01", repeat=n)]
    for code in itertools.combinations(w[:2] + w[14:], 3):
        got, seen = ns["two_readings"](code), {}
        for n in range(1, 6):
            for ws in itertools.product(code, repeat=n):
                seen[s] = seen.get(s := "".join(ws), 0) + 1
        best = min((len(s) for s, c in seen.items() if c > 1), default=None)
        if got and best and len(got) > best:
            bad.append(f"two_readings は「最短」と言うが、{code} で長さ {len(got)}（最短は {best}）")
            return


def perfect_claim():
    """すき間のない符号の長さの言い切り。1 か所を直すもの（ハミング）は 2^r - 1 でいくらでも長い"""
    fit = lambda t: [n for n in range(2 * t + 2, 500)
                     if (s := sum(math.comb(n, i) for i in range(t + 1))) & (s - 1) == 0]
    if fit(1)[-1] != 255 or 23 not in fit(3):
        bad.append("すき間のない符号の計算が合わない")
    for para in text("ch12").split("\n\n"):
        if re.search(r"すき間のない符号[^\n]*長さが 23 で止ま", para) and "ハミング" not in para:
            bad.append("ch12：すき間のない符号の長さは 23 で止まらない（ハミング符号は長くできる）")


def claims():
    """2026-12-27 読者レビュー【誤り】4 件。定理の抜けた条件と、言い過ぎ"""
    # 定理5.2：10 個組に短い列から順に配ると、一意に復号できない代わりに H を割る。だから条件が要る
    ps = sorted((.05**sum(g) * .95**(10 - sum(g)) for g in itertools.product((0, 1), repeat=10)), reverse=True)
    short = sum(p * ((i + 1).bit_length() - 1) for i, p in enumerate(ps)) / 10
    theorem = next((p for p in text("ch05").split("\n\n") if "**定理 5.2" in p), "")
    if short < h2(.05) and "一意に復号" not in theorem:
        bad.append(f"定理5.2 に「一意に復号できる」の条件が無い（無いと 1 文字 {short:.3f} ビットで H={h2(.05):.3f} を割る）")
    # 完全符号：長さ 15 に、ハミングと同じ大きさで線形でないもの（ワシリエフ 1962）がある
    ham = [w for w in range(128) if functools.reduce(lambda x, i: x ^ (i + 1) * (w >> i & 1), range(7), 0) == 0]
    code = {u | (u ^ h) << 7 | ((u.bit_count() + (h == ham[1])) & 1) << 14 for u in range(128) for h in ham}
    cover = {c ^ e for c in code for e in [0] + [1 << i for i in range(15)]}
    other = len(code) == 2048 and len(cover) == 2**15 and any(a ^ b not in code for a in list(code)[:50] for b in code)
    for name in ("ch12", "appendix_c"):
        if other and re.search(r"\*\*それで全部\*\*|完全符号はほかに無い", text(name)):
            bad.append(f"{name}：完全符号は「これで全部」ではない（無いのは、長さと直せる数のほかの組み合わせ）")
    # 演習8.1：縮めたファイルにも規則は残っている（戻してから予測係に渡すと、ずっと小さくなる）
    ans = text("appendix_a")
    if "残っている規則が無いから" in ans:
        bad.append("演習8.1：縮めたファイルに規則が残っていない、は誤り（戻してから縮めれば 15,652 バイト）")
    near("appendix_a", "15,652 バイトになります", 15652, len(squeeze(boc[:60000], Predictor())), 0)
    # 演習14.1：間違いが偶数人なら、伝言は正しい
    q = 1 - 1 / (1 + math.exp(3))
    if (1 + (2 * q - 1)**5) / 2 > q**5 + .01 and re.search("合っていて初めて正しい便り", ans):
        bad.append("演習14.1：間違いが偶数人なら伝言は正しい（「全員が正しいときだけ」は誤り）")


heal_counts(), shortest_claim(), perfect_claim(), claims()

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
