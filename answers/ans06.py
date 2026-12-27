"""第6章の演習の解答（付録A）

実行：python3 answers/ans06.py
第6章のコード（ch06.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch06.py").read_text(encoding="utf-8"))

print(read(F(3, 5), 5))


def squash2(data, gain):
    enc, seen, n = Encoder(), ledger(), 256
    for x in data:
        a = sum(seen[:x])
        enc.put(a, a + seen[x], n)
        seen[x] += gain
        n += gain
    return len(enc.finish())


print([squash2(boc, g) for g in (1, 8, 32)])


def squash1(data):
    enc, pages, last = Encoder(), {}, 0
    for x in data:
        seen = pages.setdefault(last, ledger())
        a = sum(seen[:x])
        enc.put(a, a + seen[x], sum(seen))
        seen[x] += 32
        last = x
    return len(enc.finish())


print(squash1(boc))
