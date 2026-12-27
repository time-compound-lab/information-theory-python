"""第2章の演習の解答（付録A）

実行：python3 answers/ans02.py
第2章のコード（ch02.py）を表示なしで動かしてから、その続きとして動かします。
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch02.py").read_text(encoding="utf-8"))

odd = {("晴", "雲なし"): 0.90, ("雨", "雲なし"): 0.00,
       ("晴", "雲あり"): 0.05, ("雨", "雲あり"): 0.05}
print("何も見ない H(X)", round(entropy([.95, .05]), 3))
print("雲ありの日　　　", entropy([.5, .5]))
print("平均　　　　　　", 0.1 * entropy([.5, .5]))


part = alice[:2000]
now2, next2 = part[:-1], part[1:]
print("見かけ", round(mutual(now2, next2), 3))
print("偶然の分", round(floor(now2, next2), 3))
print("差", round(mutual(now2, next2)
                 - floor(now2, next2), 3))
