# 記録の一覧の複数列での並べ替え（第十四陣・U4143）。列ごとに昇順か降順を指定して記録の一覧を並べる。欠損は各列の最後に置く。外部へ通信せず、ファイルも書かない。
# {"責務":{"sort_rows":"記録の一覧を、指定の列の順と向きで並べ、同じ値の行は元の順を保つ"},
#  "処理":["records が一覧か、各行が辞書かを確かめる","keys が空でないか、各項目が（列名, 向き）の組か、向きが asc か desc かを確かめる","列を後ろから一つずつ、欠損を後ろに置いて安定に並べ替える","最初の列から順に並んだ結果になる"],
#  "引数":{"records":"記録の一覧（各行は列名から値への辞書）","keys":"並べる列の一覧。各項目は（列名, 向き）の組で、向きは \"asc\"（昇順）か \"desc\"（降順）"},
#  "戻り値":{"型":"list","内容":"並べ替えた行（辞書）の新しい一覧。元の一覧は変えない。同じ値の行は元の順を保つ"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"ValueError":"records が一覧でない時、行が辞書でない時、keys が空の時、項目の形や向きが不正な時"}}

# 並べる向きの許される値
_DIRECTIONS = ("asc", "desc")


def sort_rows(records, keys):
    # 記録の一覧か、各行が辞書かを確かめる
    if not isinstance(records, list):
        raise ValueError("records は一覧にしてください")
    for row in records:
        if not isinstance(row, dict):
            raise ValueError("各行は辞書にしてください")

    # 列の指定が空なら、どの列で並べるか決まらないので拒否する
    if not isinstance(keys, (list, tuple)) or len(keys) == 0:
        raise ValueError("並べる列の指定が空です")
    for key in keys:
        if not isinstance(key, (list, tuple)) or len(key) != 2:
            raise ValueError("列の指定は（列名, 向き）の組にしてください")
        if key[1] not in _DIRECTIONS:
            raise ValueError("向きは asc か desc にしてください: %r" % (key[1],))

    # 結果は元の一覧を変えないよう、コピーの上で並べ替える
    result = list(records)

    # 最後の列から順に並べ替えると、最初の列が最も強い並び順になる（安定な並べ替えの性質を使う）
    for column, direction in reversed(keys):
        present = []
        missing = []
        for row in result:
            cell = row.get(column)
            # 欠損（キー無し・None・空文字）は向きに関係なく、この列の最後に置く
            if cell is None or cell == "":
                missing.append(row)
            else:
                present.append(row)
        # 向きに合わせて値の順に並べる。reverse 指定でも同じ値の行の元の順は保たれる
        present.sort(key=lambda r: r[column], reverse=(direction == "desc"))
        result = present + missing
    return result
