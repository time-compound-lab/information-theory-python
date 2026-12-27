"""第5章の演習の解答（付録A）

実行：python3 answers/ans05.py
第5章のコード（ch05.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch05.py").read_text(encoding="utf-8"))

fib = [1, 1, 2, 3, 5, 8, 13, 21]
ls = huffman(dict(enumerate(fib)))
print(list(ls.values()))


story = open("text/bocchan.txt", "rb").read().decode()
counts = shares(story)
ls = huffman(counts)
body = sum(ls[ch] for ch in story) / 8
print(f"本体 {body:.0f}  表 {4 * len(ls)}",
      f" 合計 {body + 4 * len(ls):.0f}")


alice = open("text/alice.txt", "rb").read()
boc = open("text/bocchan.txt", "rb").read()
counts = {x: alice.count(x) + 1 for x in range(256)}
ls = huffman(counts)
print(sum(ls[x] for x in boc) // 8, "バイト（元は",
      len(boc), "）")
