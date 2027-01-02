# {"責務":{"judge":"ラベルの列を多数決と閾値と同点の規則で一つの結果にまとめる"},
#  "引数":{"labels":"判定の列（空でない文字列のリスト）","threshold":"採用に要する得票率（0 以上 1 未満）"},
#  "戻り値":{"result":"採用したラベル、または 保留"},"エラー":{"ValueError":"空入力・空ラベル・閾値の範囲外"},
#  "副作用":"なし"}
def judge(labels, threshold=0.5):
    # 入力の検査: 空の列、空のラベル、範囲外の閾値は誤りとして拒否する
    if not labels:
        raise ValueError("判定の列が空です。")
    if any((not isinstance(x, str)) or x == "" for x in labels):
        raise ValueError("ラベルは空でない文字列にしてください。")
    if not (isinstance(threshold, (int, float)) and 0 <= threshold < 1):
        raise ValueError("閾値は 0 以上 1 未満にしてください。")
    # 票数を数え、最多の票を探す
    counts = {}
    for x in labels:
        counts[x] = counts.get(x, 0) + 1
    top = max(counts.values())
    winners = [k for k, v in counts.items() if v == top]
    # 同点は保留（推測しない）
    if len(winners) > 1:
        return "保留"
    # 閾値は「より大きい」で比べる。ちょうど閾値は保留
    if top / len(labels) > threshold:
        return winners[0]
    return "保留"
