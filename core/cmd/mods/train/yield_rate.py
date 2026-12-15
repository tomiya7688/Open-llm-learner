# 歩留まりと生産量の集計（U3607）。投入量と産出量の組の列から、歩留まり（％、小数第1位）・合計・一日の平均を出す純粋な関数。
# ファイルや外部には触れず、標準ライブラリだけを使う。
import math
from decimal import Decimal, ROUND_HALF_UP


# {"責務":"数の一つを検査し、float にして返す（bool と文字列は拒否し、NaN・無限大も拒否する）",
#  "処理":["bool と int・float 以外を TypeError で拒否する","float に変換し、範囲外の大きさ（OverflowError）も ValueError にする","有限でない値を ValueError で拒否する"],
#  "引数":{"x":"検査する数"},
#  "戻り値":{"float":"検査して変換した数"},
#  "エラー":{"TypeError":"数が int・float 以外、または bool の場合","ValueError":"数が有限でない場合"}}
def _number(x):
    # bool は int の一種だが、数として扱わない
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError("数は int か float で指定してください")
    try:
        v = float(x)
    except OverflowError:
        raise ValueError("数が有限でない（大きすぎる）です")
    if not math.isfinite(v):
        raise ValueError("数は有限な値で指定してください")
    return v


# {"責務":"投入量と産出量の組の列を検査し、(投入量, 産出量) の float の組の list にする",
#  "処理":["items が list か tuple で、1 行以上あることを確かめる","各行が投入量と産出量の二つの要素の list か tuple であることを確かめる","各数を _number で検査し、投入量が 0 より大きいこと、産出量が 0 以上であることを確かめる"],
#  "引数":{"items":"投入量と産出量の組の list か tuple"},
#  "戻り値":{"list":"(投入量, 産出量) の float の組の list（行の順のまま）"},
#  "副作用":"なし（引数を書き換えない）",
#  "エラー":{"ValueError":"items が list・tuple でない、空、行の形が合わない、投入量が 0 以下、産出量が負、数が有限でない場合","TypeError":"数が int・float 以外（bool を含む）の場合"}}
def _rows(items):
    if not isinstance(items, (list, tuple)):
        raise ValueError("items は list か tuple で指定してください")
    if len(items) == 0:
        raise ValueError("items は 1 行以上必要です")
    rows = []
    for i, r in enumerate(items):
        if not isinstance(r, (list, tuple)) or len(r) != 2:
            raise ValueError(f"{i} 行目は（投入量, 産出量）の二つの数で指定してください")
        inp = _number(r[0])
        out = _number(r[1])
        if inp <= 0:
            raise ValueError(f"{i} 行目の投入量は 0 より大きい数にしてください")
        if out < 0:
            raise ValueError(f"{i} 行目の産出量は 0 以上にしてください")
        rows.append((inp, out))
    return rows


# {"責務":"投入量と産出量の列から、歩留まり（％、小数第1位）・投入と産出の合計・一日（一行）の平均産出量を出す",
#  "処理":["_rows で全行を検査し、(投入量, 産出量) の列にする","投入量の合計と産出量の合計を出す","歩留まりを 産出量の合計 ÷ 投入量の合計 × 100 で求め、小数第1位まで四捨五入する（Decimal の ROUND_HALF_UP）","一日の平均を 産出量の合計 ÷ 行数 で求める"],
#  "引数":{"items":"投入量と産出量の組の list か tuple（1 行が 1 日）"},
#  "戻り値":{"dict":"yield_percent（歩留まり、％、小数第1位の float）、total_input（投入量の合計）、total_output（産出量の合計）、daily_average（一日の平均産出量、float）を持つ辞書"},
#  "副作用":"なし（引数を書き換えない）",
#  "エラー":{"ValueError":"items が空、list・tuple でない、行の形が合わない、投入量が 0 以下、産出量が負、数が有限でない場合","TypeError":"数が int・float 以外（bool を含む）の場合"},
#  "補足":"投入量の合計が 0 になることはない（各行が 0 より大きいため）。一日の平均は行数で割る"}
def yield_summary(items):
    rows = _rows(items)
    total_in = sum(inp for inp, _ in rows)
    total_out = sum(out for _, out in rows)
    ratio = total_out / total_in * 100
    # 小数第1位への丸めは、二進の誤差を避けるため Decimal の文字列から行う
    percent = float(Decimal(repr(ratio)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
    return {
        "yield_percent": percent,
        "total_input": total_in,
        "total_output": total_out,
        "daily_average": total_out / len(rows),
    }
