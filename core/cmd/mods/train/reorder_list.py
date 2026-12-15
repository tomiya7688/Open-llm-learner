# 発注が必要な品目の一覧（U3615）。品目・在庫数・最低在庫・発注の単位の行から、在庫数が最低在庫を下回る品目と発注数を求める純粋な関数。
# 決めた点: 行は (品目, 在庫数, 最低在庫, 発注の単位) の 4 要素の list か tuple とし、在庫数と最低在庫は int の 0 以上、発注の単位は int の 1 以上（bool は拒否）。発注数は「最低在庫との差」を単位の倍数に切り上げた数とし、結果は入力の行の順に並べる。
# ファイルや外部には触れず、標準ライブラリだけを使う。不正な行は ValueError で止める。


# {"責務":"整数の値を検査する（bool・float・文字列は拒否し、下限より小さい値も拒否する）",
#  "処理":["bool と int 以外を TypeError で拒否する","下限より小さい値を ValueError で拒否する"],
#  "引数":{"value":"検査する値","name":"エラー文に使う項目名","minimum":"許す最小の値"},
#  "戻り値":{"int":"検査を通った値（そのまま返す）"},
#  "エラー":{"TypeError":"int 以外、または bool の場合","ValueError":"下限より小さい場合"},
#  "副作用":{}}
def _int_at_least(value, name, minimum):
    # bool は int の一種だが、個数として扱わない
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int で指定してください")
    if value < minimum:
        raise ValueError(f"{name} は {minimum} 以上で指定してください")
    return value


# {"責務":"発注が必要な品目を一覧にし、発注数を求める",
#  "処理":["rows が list か tuple であることを確かめる","各行を 4 要素として検査する","在庫数が最低在庫を下回る行について、差を単位の倍数に切り上げて発注数とする","入力の行の順に結果を並べる"],
#  "引数":{"rows":"(品目, 在庫数, 最低在庫, 発注の単位) の行の列"},
#  "戻り値":{"list":"品目・在庫数・最低在庫・発注の単位・発注数を持つ dict の列（在庫数が最低在庫以上の品目は含めない）"},
#  "エラー":{"ValueError":"rows が列でない、行が 4 要素でない、品目が空の文字列、数の範囲が不正な場合","TypeError":"数が int でない場合"},
#  "副作用":{}}
def reorder_list(rows):
    if not isinstance(rows, (list, tuple)):
        raise ValueError("行は list か tuple の列で指定してください")
    out = []
    for i, row in enumerate(rows):
        if not isinstance(row, (list, tuple)) or len(row) != 4:
            raise ValueError(f"{i} 番目の行は (品目, 在庫数, 最低在庫, 発注の単位) の 4 要素で指定してください")
        item, stock, minimum, unit = row
        if not isinstance(item, str) or item == "":
            raise ValueError(f"{i} 番目の品目は空でない文字列で指定してください")
        stock = _int_at_least(stock, f"{i} 番目の在庫数", 0)
        minimum = _int_at_least(minimum, f"{i} 番目の最低在庫", 0)
        unit = _int_at_least(unit, f"{i} 番目の発注の単位", 1)
        # 在庫数が最低在庫以上なら発注は不要
        if stock >= minimum:
            continue
        # 最低在庫との差を単位の倍数に切り上げる（整数の演算だけで求める）
        gap = minimum - stock
        order_qty = -(-gap // unit) * unit
        out.append({
            "item": item,
            "stock": stock,
            "minimum": minimum,
            "unit": unit,
            "order_qty": order_qty,
        })
    return out
