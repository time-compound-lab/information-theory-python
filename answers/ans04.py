"""第4章の演習の解答（付録A）

実行：python3 answers/ans04.py
第4章のコード（ch04.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch04.py").read_text(encoding="utf-8"))

ls = dict(zip("ABCDEF", (2, 2, 3, 3, 3, 4)))
words = codes(ls).values()
print(*words, " 席", seats(ls.values()))


print(two_readings(["10", "0", "11001", "110"]))
