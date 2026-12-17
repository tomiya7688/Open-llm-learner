# TAH の比較実験の結果（名前・損失・KV の量）を、損失の小さい順の表と最良の名前にまとめる純粋な関数。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 損失の並び替えは安定ソートにし、同点は入力で先に書かれた要素を先にする（最良も先の要素）
# 判断: 損失が bool の時は型違いとして TypeError にする（数値として扱わない）
# 判断: 損失の NaN と無限大は ValueError、kv_bytes の負の値は ValueError にする
# 判断: loss_diff_vs_best は「その行の損失 − 最良の損失」とする（最良の行は 0）

import math

_REQUIRED = ("name", "loss", "kv_bytes")


# {"責務":{"_is_int":"値が整数か調べる（bool は整数として扱わない）"},
#  "引数":{"value":"調べる値"},
#  "戻り値":"整数なら True、そうでなければ False"}
def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


# {"責務":{"_check_row":"比較の 1 行を確かめ、名前・損失・KV の量の組にして返す"},
#  "処理":["行が辞書か確かめる","必須のキー（name・loss・kv_bytes）があるか確かめる","名前は文字列、損失は有限の数値、KV の量は 0 以上の整数か確かめる"],
#  "引数":{"row":"比較の 1 行（辞書）","index":"行の位置（0 始まり、エラー文に使う）"},
#  "戻り値":"(名前, 損失, KV の量) の組",
#  "副作用":"なし",
#  "エラー":{"TypeError":"行が辞書でない時、名前が文字列でない時、損失が数値でない時（bool を含む）、KV の量が整数でない時","ValueError":"キーが無い時、損失が NaN・無限大の時、KV の量が負の時"}}
def _check_row(row, index):
    if not isinstance(row, dict):
        raise TypeError("rows の " + str(index) + " 番目は辞書で指定してください")
    for key in _REQUIRED:
        if key not in row:
            raise ValueError("rows の " + str(index) + " 番目に " + key + " がありません")

    name = row["name"]
    if not isinstance(name, str):
        raise TypeError("rows の " + str(index) + " 番目の name は文字列で指定してください")

    loss = row["loss"]
    if isinstance(loss, bool) or not isinstance(loss, (int, float)):
        raise TypeError("rows の " + str(index) + " 番目の loss は数値で指定してください")
    if math.isnan(loss) or math.isinf(loss):
        raise ValueError("rows の " + str(index) + " 番目の loss に NaN や無限大は使えません")

    kv = row["kv_bytes"]
    if not _is_int(kv):
        raise TypeError("rows の " + str(index) + " 番目の kv_bytes は整数で指定してください")
    if kv < 0:
        raise ValueError("rows の " + str(index) + " 番目の kv_bytes は 0 以上で指定してください")

    return (name, loss, kv)


# {"責務":{"compare_rows":"比較の結果を損失の小さい順の表にし、最良の名前を求める"},
#  "処理":["rows が一覧で 1 件以上あるか確かめる","各行を _check_row で確かめる","損失で安定ソートし、最小の行を最良とする","各行に最良との損失の差を付けて表にする"],
#  "引数":{"rows":"辞書の一覧。各辞書は name（文字列）・loss（数値）・kv_bytes（0 以上の整数）を持つ"},
#  "戻り値":{"table":"name・loss・kv_bytes・loss_diff_vs_best を持つ辞書の一覧（損失の小さい順）","best":"損失が最小の name（同点は先の要素）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"rows が一覧でない時、各要素や項目の型が違う時","ValueError":"rows が空の時、必須キーが無い時、値の範囲が不正な時"}}
def compare_rows(rows):
    if not isinstance(rows, (list, tuple)):
        raise TypeError("rows は辞書の一覧（リストまたはタプル）で指定してください")
    if len(rows) == 0:
        raise ValueError("rows は 1 件以上指定してください")

    checked = []
    for i, row in enumerate(rows):
        checked.append(_check_row(row, i))

    # sorted は安定ソートなので、同点は入力の先の要素が先に残る
    ordered = sorted(checked, key=lambda item: item[1])
    best_loss = ordered[0][1]

    table = []
    for name, loss, kv in ordered:
        table.append({
            "name": name,
            "loss": loss,
            "kv_bytes": kv,
            "loss_diff_vs_best": loss - best_loss,
        })
    return {"table": table, "best": table[0]["name"]}
