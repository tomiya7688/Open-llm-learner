# 工程ごとの時間の表（U3614）。工程名・所要時間（分）の列を、工程の順の表・合計時間（時間と分）・割合（％）にする純粋な関数。
# 決めた点: 同じ工程名の行は時間を合計して一つにし、工程の順は最初に現れた順にする。所要時間は整数の分だけを受け付け、小数は TypeError にする。割合は小数第1位を四捨五入（HALF_UP）する。
# 標準ライブラリだけを使い、ファイルや外部には触れない。空の列は合計が 0 になり割合を出せないため ValueError にする。

from decimal import Decimal, ROUND_HALF_UP


# {"責務":"一行の工程名と所要時間を検査し、組にして返す",
#  "処理":["2 要素の list か tuple であることを確かめる","工程名が空でない str であることを確かめる","所要時間が int（bool を除く）であることを確かめる","所要時間が 0 より大きいことを確かめる"],
#  "引数":{"row":"（工程名, 所要時間（分））の 2 要素の列","i":"行の番号（0 始まり、エラー文に使う）"},
#  "戻り値":{"tuple":"（工程名, 所要時間（分）の int）の組"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"2 要素でない、工程名が空、所要時間が 0 以下の場合","TypeError":"工程名が str でない、または所要時間が int でない（bool・小数を含む）場合"}}
def _step(row, i):
    # 行の形を先に確かめる
    if not isinstance(row, (list, tuple)) or len(row) != 2:
        raise ValueError(f"行 {i} は（工程名, 所要時間（分））の 2 要素で指定してください")
    name, minutes = row
    if not isinstance(name, str):
        raise TypeError(f"行 {i} の工程名は str で指定してください")
    if name == "":
        raise ValueError(f"行 {i} の工程名は空にできません")
    # bool は int の一種だが、分として扱わない。小数の分も受け付けない
    if isinstance(minutes, bool) or not isinstance(minutes, int):
        raise TypeError(f"行 {i} の所要時間は整数の分で指定してください")
    if minutes <= 0:
        raise ValueError(f"行 {i} の所要時間は 0 より大きい分で指定してください")
    return name, minutes


# {"責務":"工程の合計に対する一つの工程の割合（％、小数第1位、四捨五入）を出す",
#  "処理":["分と合計を Decimal にして百倍し、合計で割る","小数第1位へ HALF_UP で丸める","float にして返す"],
#  "引数":{"minutes":"工程の所要時間（分、int）","total":"合計時間（分、0 より大きい int）"},
#  "戻り値":{"float":"割合（％）。小数第1位までの値"},
#  "副作用":"なし",
#  "エラー":{},
#  "補足":"各工程の割合を丸めて足した値は、100 から 0.1 ずれることがある。表示の都合で丸めた値をそのまま使う"}
def _share(minutes, total):
    # 丸めは Decimal で行い、0.25 のような境界値を一貫して上へ丸める
    value = Decimal(minutes) * 100 / Decimal(total)
    return float(value.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


# {"責務":"工程名と所要時間の列を、工程の順の表・合計時間（時間と分）にする",
#  "処理":["rows が空でない list か tuple であることを確かめる","各行を _step で検査する","同じ工程名の時間を合計し、最初に現れた順に並べる","合計時間を時間と分に分け、各工程の割合を出す"],
#  "引数":{"rows":"（工程名, 所要時間（分））の 2 要素の列の list か tuple"},
#  "戻り値":{"dict":"table（工程名・minutes・share の辞書の list）、total_minutes（合計の分）、total（hours と minutes を持つ辞書）を持つ辞書"},
#  "副作用":"なし（引数を書き換えない）",
#  "エラー":{"ValueError":"rows が list・tuple でない、空、行の形が不正、工程名が空、所要時間が 0 以下の場合","TypeError":"工程名が str でない、または所要時間が int でない場合"}}
def process_table(rows):
    if not isinstance(rows, (list, tuple)):
        raise ValueError("rows は list か tuple で指定してください")
    if len(rows) == 0:
        raise ValueError("rows は 1 行以上で指定してください")
    order = []
    sums = {}
    for i, r in enumerate(rows):
        name, minutes = _step(r, i)
        # 最初に現れた工程名の位置を保つ
        if name not in sums:
            order.append(name)
            sums[name] = 0
        sums[name] += minutes
    total = sum(sums.values())
    table = [
        {"name": name, "minutes": sums[name], "share": _share(sums[name], total)}
        for name in order
    ]
    hours, minutes = divmod(total, 60)
    return {"table": table, "total_minutes": total, "total": {"hours": hours, "minutes": minutes}}
