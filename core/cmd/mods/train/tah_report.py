# TAH の結果を Markdown の表の文字列にする純粋な関数。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: セルの値が無い（キーが無い・None）時は空欄にする
# 判断: セルの中の改行（CRLF・LF・CR）は空白 1 つに置き換える
# 判断: セルの中の | は \| に置き換える（既存のバックスラッシュはそのまま残す）
# 判断: 表の末尾に改行は付けない。rows が空の時は見出しと区切り行だけの表にする

_SEPARATOR_CELL = "---"


# {"責務":{"_cell":"表のセルに入れる文字列を作る（改行を空白にし、| を \\| にする）"},
#  "処理":["None なら空文字にする","文字列に変換する","CRLF・LF・CR を空白にする","| を \\| に置き換える"],
#  "引数":{"value":"セルの値"},
#  "戻り値":"Markdown の表のセルに入れられる文字列",
#  "副作用":"なし"}
def _cell(value):
    if value is None:
        return ""
    text = str(value)
    text = text.replace("\r\n", " ").replace("\n", " ").replace("\r", " ")
    return text.replace("|", "\\|")


# {"責務":{"_check_columns":"列名の一覧が空でない文字列の一覧か確かめる"},
#  "引数":{"columns":"列名の一覧"},
#  "戻り値":"列名のリスト",
#  "副作用":"なし",
#  "エラー":{"TypeError":"columns が一覧でない時、列名が文字列でない時","ValueError":"columns が空の時"}}
def _check_columns(columns):
    if not isinstance(columns, (list, tuple)):
        raise TypeError("columns は列名の一覧（リストまたはタプル）で指定してください")
    if len(columns) == 0:
        raise ValueError("columns は 1 件以上指定してください")
    for i, name in enumerate(columns):
        if not isinstance(name, str):
            raise TypeError("columns の " + str(i) + " 番目は文字列で指定してください")
    return list(columns)


# {"責務":{"markdown_table":"辞書の列を Markdown の表の文字列にする"},
#  "処理":["columns を確かめる","rows が一覧か、各要素が辞書かを確かめる","見出しの行と区切りの行を作る","各行を列名の順に並べ、値を _cell で整える","行を改行でつないで返す"],
#  "引数":{"rows":"辞書の一覧。各辞書のキーは列名に対応する","columns":"表の列名の一覧（空でない）"},
#  "戻り値":"Markdown の表の文字列（見出し・区切り・各行）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"rows が一覧でない時、rows の要素が辞書でない時、columns が一覧でない時、列名が文字列でない時","ValueError":"columns が空の時"},
#  "補足":["rows が空の時は見出しと区切りの行だけを返す","欠けた値は空欄にする"]}
def markdown_table(rows, columns):
    names = _check_columns(columns)

    if not isinstance(rows, (list, tuple)):
        raise TypeError("rows は辞書の一覧（リストまたはタプル）で指定してください")

    header = "| " + " | ".join(_cell(name) for name in names) + " |"
    separator = "| " + " | ".join([_SEPARATOR_CELL] * len(names)) + " |"
    lines = [header, separator]

    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            raise TypeError("rows の " + str(i) + " 番目は辞書で指定してください")
        cells = [_cell(row.get(name)) for name in names]
        lines.append("| " + " | ".join(cells) + " |")

    return "\n".join(lines)
