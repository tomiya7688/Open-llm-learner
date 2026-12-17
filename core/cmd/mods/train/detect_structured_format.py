#!/usr/bin/env python3
# 文字列の構造化形式（json・xml・csv・markdown_table・latex・code・plain）を判定する純粋な関数（設計書 3 の detect_structured_format）。外部への通信やファイル I/O はしない。
# 判断: 記号（英数字・かな・漢字以外の空白を除く文字）の割合が 0.3 以上なら code とする
# 判断: LaTeX は先頭が \documentclass または \begin{ で始まる時に判定する
# 判断: csv は空でない行が 2 行以上で、列数が 2 以上に揃い、先頭が < や { や [ でない時に判定する
# 判断: 判定の順は json、xml、latex、markdown_table、csv、code、plain とする（先に当たったものを返す）

import json

from csv_column_consistency import csv_column_consistency
from markdown_table_check import markdown_table_check
from xml_tag_balance import xml_tag_balance


# {"責務":{"_is_json":"文字列が JSON として読めるかを確かめる"},
#  "引数":{"s":"確かめる文字列（前後の空白を除いたもの）"},
#  "戻り値":"読めれば True"}
def _is_json(s):
    try:
        json.loads(s)
    except ValueError:
        return False
    return True


# {"責務":{"_looks_like_csv":"文字列が CSV の形（列数の揃った 2 行以上）かを確かめる"},
#  "引数":{"s":"確かめる文字列（前後の空白を除いたもの）"},
#  "戻り値":"CSV の形なら True"}
def _looks_like_csv(s):
    lines = [line for line in s.splitlines() if line.strip()]
    if len(lines) < 2:
        return False
    # 先頭が構造の記号で始まるものは CSV としない
    if lines[0].lstrip()[:1] in ("<", "{", "["):
        return False
    result = csv_column_consistency(s)
    return result["判定"] == "一致" and result["列数"] >= 2


# {"責務":{"_symbol_ratio":"空白を除いた文字のうち、英数字・かな・漢字以外の割合を求める"},
#  "引数":{"s":"数える文字列"},
#  "戻り値":"記号の割合（0 から 1 の数。文字が無ければ 0）"}
def _symbol_ratio(s):
    chars = [c for c in s if not c.isspace()]
    if not chars:
        return 0.0
    symbols = [c for c in chars if not c.isalnum()]
    return len(symbols) / len(chars)


# {"責務":{"detect_structured_format":"文字列の先頭と構造の検査結果から、形式名を一つ返す"},
#  "処理":["文字列か確かめる","空なら plain とする","先頭が { か [ で JSON として読めれば json とする","先頭が < でタグの対応が一致し、タグが一つ以上あれば xml とする","先頭が LaTeX の命令なら latex とする","表の検査が一致し表が一つ以上あれば markdown_table とする","CSV の形なら csv とする","記号の割合が高ければ code とする","どれでもなければ plain とする"],
#  "引数":{"text":"判定する文字列"},
#  "戻り値":{"形式":"json・xml・csv・markdown_table・latex・code・plain のいずれか","理由":"判定の根拠の短い文言"},
#  "エラー":"text が文字列でないときは ValueError",
#  "補足":["判定できないものは plain を返す","壊れた構造は、その形式としては判定しない"]}
def detect_structured_format(text):
    if not isinstance(text, str):
        raise ValueError("text は文字列で指定してください")

    s = text.strip()
    if s == "":
        return {"形式": "plain", "理由": "空の入力"}

    # JSON は先頭の記号で候補を絞り、読めたものだけ json とする
    if s[0] in "{[" and _is_json(s):
        return {"形式": "json", "理由": "JSON として読めた"}

    # XML・HTML は先頭が < で、タグの対応が一致し、タグが一つ以上あるもの
    if s[0] == "<":
        xml = xml_tag_balance(s)
        if xml["判定"] == "一致" and xml["タグ数"] > 0:
            return {"形式": "xml", "理由": "タグの対応が一致している"}

    # LaTeX は先頭の命令で判定する
    if s.startswith("\\documentclass") or s.startswith("\\begin{"):
        return {"形式": "latex", "理由": "先頭が LaTeX の命令"}

    # Markdown の表は、表が一つ以上あり、列数がすべて揃っているもの
    md = markdown_table_check(s)
    if md["判定"] == "一致" and md["表数"] > 0:
        return {"形式": "markdown_table", "理由": "表の列数が揃っている"}

    if _looks_like_csv(s):
        return {"形式": "csv", "理由": "行の列数が揃っている"}

    # 上のどれにも当たらず、記号の割合が高いものは code とする
    if _symbol_ratio(s) >= 0.3:
        return {"形式": "code", "理由": "記号の割合が高い"}

    return {"形式": "plain", "理由": "どの形式にも当たらない"}
