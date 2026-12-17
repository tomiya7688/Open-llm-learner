#!/usr/bin/env python3
# XML の属性値に引用符が無い箇所を列挙する純粋な関数（構造化言語の学習前検査）。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: XML としての整形は検査せず、タグの形から属性を拾う（壊れた XML でも列挙できるようにする）
# 判断: 注釈（<!-- -->）は同じ長さの空白に置き換えて、注釈の中のタグを数えない
# 判断: 引用符の中の「>」や「=」は値の一部として扱う
# 判断: 属性の値が引用符で始まらないものを、引用符が無い値とする

import re

_COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
# 開始タグ（引用符の中の > を含むタグも 1 つとして拾う）
_TAG = re.compile(r"""<[A-Za-z_:][^<>"']*(?:(?:"[^"]*"|'[^']*')[^<>"']*)*>""")
# 属性（名前 = 値）。値は引用符付きか、引用符の無い語
_ATTR = re.compile(r"""\s([A-Za-z_:][-\w:.]*)\s*=\s*("[^"]*"|'[^']*'|[^\s"'<>=`]+)""")


# {"責務":{"_blank_comments":"注釈を同じ長さの空白に置き換え、位置を変えずに注釈の中のタグを無視する"},
#  "引数":{"text":"XML の文字列"},
#  "戻り値":"注釈を空白にした文字列（長さは元と同じ）"}
def _blank_comments(text):
    return _COMMENT.sub(lambda m: " " * len(m.group(0)), text)


# {"責務":{"xml_attribute_quote_check":"XML の開始タグの属性のうち、引用符の無い値を列挙する"},
#  "処理":["文字列か、空でないかを確かめる","注釈を空白にして、開始タグを順に拾う","タグの中の属性を拾い、値が引用符で始まらないものを記録する"],
#  "引数":{"text":"検査する XML の文字列"},
#  "戻り値":{"ok":"引用符の無い値が無ければ true","unquoted":"引用符の無い属性の列（位置は 0 始まり、属性名と値を持つ）"},
#  "エラー":{"TypeError":"text が文字列でない時","ValueError":"text が空の時"},
#  "補足":["属性が無いタグや、閉じていないタグは列挙の対象にしない"]}
def xml_attribute_quote_check(text):
    if not isinstance(text, str):
        raise TypeError("text は文字列で指定してください")
    if text.strip() == "":
        raise ValueError("text は空でない文字列で指定してください")

    body = _blank_comments(text)
    unquoted = []
    for tag in _TAG.finditer(body):
        base = tag.start()
        for attr in _ATTR.finditer(tag.group(0)):
            value = attr.group(2)
            # 引用符で始まる値は正しく囲まれている
            if value[0] in "\"'":
                continue
            unquoted.append({"位置": base + attr.start(2), "属性": attr.group(1), "値": value})

    return {"ok": not unquoted, "unquoted": unquoted}
