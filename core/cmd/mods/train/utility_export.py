# 補助機能の結果の書き出し（U3307）の純粋関数。表（列名と行）を CSV と Markdown の表の文字列にする。
# 標準ライブラリの csv と io だけを使い、ファイルや通信には触れない。
# 画面の側（gui/learn/utility_export.js）と同じ規則で作る。セルは文字列か整数に限り、小数の表記の違い（1.0 と 1 など）を避ける。

import csv
import io


# {"責務":"表の形（列名と行）を検査し、列名の tuple と行の list に整える","処理":["列名が空でない文字列の一覧かを確かめる","各行が列名と同じ長さの一覧かを確かめる","各セルを文字列にする（None は空文字。int は文字列にする）"],"引数":{"columns":"列名の一覧（空でない文字列）","rows":"行の一覧（各行は columns と同じ長さの一覧）"},"戻り値":"(列名の tuple, 文字列の行の list) の組","副作用":"なし","エラー":"形が合わない時は ValueError"}
def _check_table(columns, rows):
    # 列名は list か tuple に限る（文字列そのものは列の一覧として扱わない）
    if not isinstance(columns, (list, tuple)):
        raise ValueError("列名は一覧（list か tuple）で渡してください")
    if len(columns) == 0:
        raise ValueError("列名を一つ以上入れてください")
    for c in columns:
        # 空の文字列と空白だけの列名は拒否する
        if not isinstance(c, str) or c.strip() == "":
            raise ValueError("列名は空でない文字列で入れてください")
    if not isinstance(rows, (list, tuple)):
        raise ValueError("行は一覧（list か tuple）で渡してください")
    out_rows = []
    for i, row in enumerate(rows):
        # 行は一覧に限り、列名と同じ長さでなければならない
        if not isinstance(row, (list, tuple)):
            raise ValueError("行 %d は一覧（list か tuple）で渡してください" % (i + 1))
        if len(row) != len(columns):
            raise ValueError("行 %d の長さが列名の数と合いません" % (i + 1))
        out_rows.append([_cell_text(v, i + 1) for v in row])
    return tuple(columns), out_rows


# {"責務":"1 個のセルの値を文字列にする（None は空文字、int は十進の文字列。小数・真偽値・他の型は拒否する）","処理":["None なら空文字にする","bool を除く int なら str にする","文字列ならそのまま返す","それ以外は ValueError にする"],"引数":{"value":"セルの値","row_no":"行の番号（1 から。エラーの文言に使う）"},"戻り値":"文字列","副作用":"なし","エラー":"小数・真偽値・その他の型は ValueError"}
def _cell_text(value, row_no):
    if value is None:
        return ""
    if isinstance(value, bool):
        raise ValueError("行 %d のセルに真偽値は使えません（文字列で渡してください）" % row_no)
    if isinstance(value, int):
        return str(value)
    if isinstance(value, str):
        return value
    raise ValueError("行 %d のセルは文字列か整数で渡してください" % row_no)


# {"責務":"表を CSV の文字列にする（引用符・改行を csv モジュールで正しく扱う）","処理":["_check_table で形を確かめる","列名を 1 行目に書く","各行を csv.writer で書く（改行は LF）"],"引数":{"columns":"列名の一覧（空でない文字列）","rows":"行の一覧（各行は columns と同じ長さ）"},"戻り値":"CSV の文字列（末尾に改行あり）","副作用":"なし","エラー":"形が合わない時は ValueError"}
def table_to_csv(columns, rows):
    cols, body = _check_table(columns, rows)
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(list(cols))
    for row in body:
        writer.writerow(row)
    return buf.getvalue()


# {"責務":"セル 1 個を Markdown の表に入れられる文字にする（| は \\| にし、改行は空白にする）","処理":["\\r\\n・\\r・\\n を空白 1 個にする","| を \\| にする"],"引数":{"text":"セルの文字列"},"戻り値":"Markdown の表のセルの文字列","副作用":"なし","エラー":"なし"}
def _md_cell(text):
    # 改行は先に空白にする（\r\n を二つの空白にしないため、\r\n を先に置き換える）
    flat = text.replace("\r\n", " ").replace("\r", " ").replace("\n", " ")
    return flat.replace("|", "\\|")


# {"責務":"表を Markdown の表の文字列にする（見出し行・区切り行（---）・本文の行を作る）","処理":["_check_table で形を確かめる","見出し行を作る","区切り行（---）を列の数だけ作る","各行をセルごとに _md_cell で整えて並べる"],"引数":{"columns":"列名の一覧（空でない文字列）","rows":"行の一覧（各行は columns と同じ長さ）"},"戻り値":"Markdown の表の文字列（末尾に改行あり）","副作用":"なし","エラー":"形が合わない時は ValueError"}
def table_to_markdown(columns, rows):
    cols, body = _check_table(columns, rows)
    lines = ["| " + " | ".join(_md_cell(c) for c in cols) + " |"]
    lines.append("| " + " | ".join("---" for _ in cols) + " |")
    for row in body:
        lines.append("| " + " | ".join(_md_cell(c) for c in row) + " |")
    return "\n".join(lines) + "\n"
