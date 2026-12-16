# 記録の一覧の行の絞り込み（第十四陣・U4142）。記録の一覧から、指定の列の値が指定の値と等しい行だけを残す。外部へ通信せず、ファイルも書かない。
# {"責務":{"filter_rows":"記録の一覧から、列の値が指定の値と等しい行を、元の順に残す"},
#  "処理":["records が一覧か、各行が辞書かを確かめる","column がどの行にも無ければ ValueError（空の一覧は行が無いので空の結果）","行の列の値が無い（キーが無い・None・空文字）なら、等しくないとみなして捨てる","値が等しい行だけを元の順に集める"],
#  "引数":{"records":"記録の一覧（各行は列名から値への辞書）","column":"絞り込みの列名","value":"等しいと判定する値"},
#  "戻り値":{"型":"list","内容":"条件に合う行（辞書）の一覧。元の順を保つ。合う行が無ければ空のリスト"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"ValueError":"records が一覧でない時、行が辞書でない時、列がどの行にも無い時"}}
def filter_rows(records, column, value):
    if not isinstance(records, list):
        raise ValueError("records は一覧にしてください")
    for row in records:
        if not isinstance(row, dict):
            raise ValueError("各行は辞書にしてください")

    # 空の一覧は調べる行が無いので、列の有無に関係なく空の結果を返す
    if not records:
        return []

    # 列がどの行にも無いなら、指定の列名の誤りとして拒否する
    if not any(column in row for row in records):
        raise ValueError("列 %r が記録にありません" % (column,))

    kept = []
    for row in records:
        cell = row.get(column)
        # 欠損（キー無し・None・空文字）は等しくないとみなすので、残さない
        if cell is None or cell == "":
            continue
        if cell == value:
            kept.append(row)
    return kept
