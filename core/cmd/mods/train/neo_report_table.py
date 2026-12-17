# Neo の結果を Markdown の表の文字列にする純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: 先頭行は列名のヘッダ、2 行目は "---" の区切り、以降は各行の値とする
# 判断: 値の中の "|" は "\|" に置き換えて、表の列が崩れないようにする
# 判断: 値の中の改行は空白 1 つに置き換えて、1 行に収める
# 判断: 値は str() で文字列にする（None は "None" と書く）
# 判断: rows が空なら、ヘッダと区切りだけを返す
# 判断: 行に余分なキーがあっても無視し、columns のキーだけを使う

# {"責務":{"_check_columns":"列名の配列の型と空でないことを確かめる"},
#  "処理":["columns が配列か確かめ、中身が文字列か確かめる","columns が空なら ValueError にする"],
#  "引数":{"columns":"表に出す列名の配列"},
#  "戻り値":"なし（不正な時は例外を投げる）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"columns が配列でない時、または中身が文字列でない時","ValueError":"columns が空の時"},
#  "補足":["to_markdown の列名の確認に使う"]}
def _check_columns(columns: list) -> None:
    # 列名は配列で受け取る
    if not isinstance(columns, list):
        raise TypeError("columns は配列で指定してください")
    # 中身は文字列だけ
    for index, name in enumerate(columns):
        if not isinstance(name, str):
            raise TypeError("columns[" + str(index) + "] は文字列で指定してください")
    # 列が 1 つもないと表にならない
    if len(columns) == 0:
        raise ValueError("columns は 1 つ以上指定してください")


# {"責務":{"_cell_text":"1 つの値を Markdown の表のセルに入る文字列にする"},
#  "処理":["値を str() で文字列にする","改行を空白に置き換える","パイプ記号をエスケープする"],
#  "引数":{"value":"表に出す値"},
#  "戻り値":{"text":"セルに入れる文字列"},
#  "副作用":"なし",
#  "エラー":{},
#  "補足":["to_markdown の各セルの作成に使う"]}
def _cell_text(value) -> str:
    # 値を文字列にする
    text = str(value)
    # 改行があると行が分かれて表が崩れるので空白にする
    text = text.replace("\r\n", " ").replace("\n", " ").replace("\r", " ")
    # 区切りの "|" は表の列の区切りと混ざるので、エスケープする
    return text.replace("|", "\\|")


# {"責務":{"to_markdown":"行の配列を Markdown の表の文字列にする"},
#  "処理":["rows が配列で、各行が辞書か確かめる","columns の型と空でないことを確かめる","各行に columns のキーがあるか確かめ、無ければ ValueError にする","ヘッダ行と区切り行を作る","各行を columns の順のセルにして並べる","行を改行でつないで返す"],
#  "引数":{"rows":"表の行。各行は列名をキーとする辞書","columns":"表に出す列名の順の配列"},
#  "戻り値":{"markdown":"Markdown の表の文字列（行は改行で区切る）"},
#  "副作用":"なし（引数の rows と columns は変えない）",
#  "エラー":{"TypeError":"rows が配列でない時、各行が辞書でない時、または columns の型が正しくない時","ValueError":"columns が空の時、または行に columns のキーが無い時"},
#  "補足":["rows が空の時は、ヘッダと区切りの 2 行だけを返す"]}
def to_markdown(rows: list, columns: list) -> str:
    # 行の配列の型を確かめる
    if not isinstance(rows, list):
        raise TypeError("rows は配列で指定してください")

    # 列名を確かめる
    _check_columns(columns)

    # 各行が辞書で、必要な列があるか確かめる
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            raise TypeError("rows[" + str(index) + "] は辞書で指定してください")
        for name in columns:
            if name not in row:
                raise ValueError("rows[" + str(index) + "] に列 " + name + " がありません")

    # ヘッダ行と区切り行。区切りは列の数だけ "---" を並べる
    lines = ["| " + " | ".join(columns) + " |"]
    lines.append("| " + " | ".join(["---"] * len(columns)) + " |")

    # 各行を columns の順に並べる
    for row in rows:
        cells = [_cell_text(row[name]) for name in columns]
        lines.append("| " + " | ".join(cells) + " |")

    # 改行でつないで返す
    return "\n".join(lines)
