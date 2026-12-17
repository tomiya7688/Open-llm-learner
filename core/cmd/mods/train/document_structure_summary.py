#!/usr/bin/env python3
# 文字列の形式・括弧の対応・言語の傾向・行数・文字数をまとめて返す純粋な関数（設計書 3 の document_structure_summary）。外部への通信やファイル I/O はしない。
# 判断: 行数は str.splitlines() の件数とし、末尾の改行は行を増やさない（"a\nb\n" は 2 行、"\n" は 1 行とする）
# 判断: 空文字列（長さ 0）だけを ValueError とし、空白だけの文字列は各判定に任せる（空白だけなら plain・other の結果になる）
# 判断: 文字数は len() の値とし、改行や空白も 1 文字として数える
# 判断: format は detect_structured_format の戻り値の「形式」の文字列だけを入れる（理由は含めない）

from detect_language_family import detect_language_family
from detect_structured_format import detect_structured_format
from bracket_balance_check import bracket_balance_check


# {"責務":{"document_structure_summary":"文字列の形式・括弧・言語・行数・文字数を一つの辞書にまとめて返す"},
#  "処理":["文字列か確かめ、空文字列なら ValueError を出す","detect_structured_format で形式を判定する","bracket_balance_check で括弧の対応を検査する","detect_language_family で言語の傾向を判定する","行数（改行で数え、末尾の改行は増やさない）と文字数を数える","五つの結果を一つの辞書にまとめて返す"],
#  "引数":{"text":"要約する文字列（空文字列は不可）"},
#  "戻り値":{"format":"detect_structured_format の戻り値の形式（json・xml・csv・markdown_table・latex・code・plain のいずれかの文字列）","brackets":"bracket_balance_check の戻り値（判定・位置・文字・理由の辞書）","language":"detect_language_family の戻り値（family・label・ratios の辞書）","lines":"行数の整数","chars":"文字数の整数"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"text が文字列でない時","ValueError":"text が空文字列の時"},
#  "補足":["brackets と language は依存先の関数が返した辞書をそのまま入れ、format だけは形式の文字列を入れる","空白だけの文字列でも、行数と文字数は数える"]}
def document_structure_summary(text):
    # 文字列以外は要約できないので TypeError を出す
    if not isinstance(text, str):
        raise TypeError("text は文字列で指定してください")
    # 空文字列は要約する内容が無いので ValueError を出す
    if text == "":
        raise ValueError("text は空でない文字列で指定してください")

    # 形式・括弧・言語の判定は、それぞれの関数の結果をそのまま使う
    structure = detect_structured_format(text)
    brackets = bracket_balance_check(text)
    language = detect_language_family(text)

    return {
        # 形式は判定名の文字列（json など）だけを入れる
        "format": structure["形式"],
        "brackets": brackets,
        "language": language,
        # 行数は改行で数え、末尾の改行では行を増やさない
        "lines": len(text.splitlines()),
        "chars": len(text),
    }
