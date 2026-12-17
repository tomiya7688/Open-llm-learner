#!/usr/bin/env python3
# CSV の各行の列数が揃っているかを検査する純粋な関数（構造化言語の学習前検査）。外部への通信やファイル I/O はしない。標準ライブラリの csv と io のみ。
# 判断: 完全に空の行（改行だけの行）は列として数えない
# 判断: 基準の列数は最初の行の列数とし、それと違う行を不一致として行番号つきで返す
# 判断: 行番号は、その行（引用符の中で改行を含む場合はその記録）を読み終えた物理行の番号（1 始まり）とする

import csv
import io


# {"責務":{"csv_column_consistency":"CSV の各行の列数を数え、最初の行と違う行を見つける"},
#  "処理":["文字列と区切り文字を確かめる","csv の読み方で行を読み、完全に空の行は除く","各行の列数を数える","最初の行の列数を基準に、違う行を行番号つきで集める","行が一つも無ければ空と判定する"],
#  "引数":{"text":"検査する CSV の文字列","delimiter":"区切り文字（1 文字）"},
#  "戻り値":{"判定":"一致・不一致・空のいずれか","列数":"基準の列数（空なら None）","行数":"数えた行の数","不一致":"列数の違う行の一覧（行は行番号、列数は実際の列数）","理由":"判定の理由の文言"},
#  "エラー":"text が文字列でない、または delimiter が 1 文字の文字列でないときは ValueError。csv として読めないときも ValueError",
#  "補足":["引用符で囲まれた改行を含む記録も 1 行として数える"]}
def csv_column_consistency(text, delimiter=","):
    if not isinstance(text, str):
        raise ValueError("text は文字列で指定してください")
    if not isinstance(delimiter, str) or len(delimiter) != 1:
        raise ValueError("delimiter は 1 文字の文字列で指定してください")

    # 各行の（行番号, 列数）を集める
    rows = []
    reader = csv.reader(io.StringIO(text), delimiter=delimiter)
    try:
        for row in reader:
            # 完全に空の行は列として扱わない
            if row == []:
                continue
            rows.append((reader.line_num, len(row)))
    except csv.Error as e:
        raise ValueError("csv として読めません: " + str(e))

    if not rows:
        return {"判定": "空", "列数": None, "行数": 0, "不一致": [], "理由": "行が無い"}

    # 最初の行の列数を基準に、違う行を集める
    expected = rows[0][1]
    mismatches = [{"行": line_no, "列数": cols} for line_no, cols in rows if cols != expected]
    if mismatches:
        return {"判定": "不一致", "列数": expected, "行数": len(rows), "不一致": mismatches, "理由": "列数の違う行がある"}
    return {"判定": "一致", "列数": expected, "行数": len(rows), "不一致": [], "理由": "全ての行の列数が揃っている"}
