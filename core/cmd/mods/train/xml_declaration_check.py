#!/usr/bin/env python3
# XML の宣言（<?xml ... ?>）が先頭にあるかを確かめる純粋な関数（構造化言語の学習前検査）。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 先頭の BOM（U+FEFF）は読み飛ばし、その後ろに空白があれば宣言とみなさない（XML の規定どおり先頭にだけ置く）
# 判断: 宣言は "<?xml" の後ろに空白が続き、最初の "?>" で閉じるものとする（改行をまたいでもよい）
# 判断: ok は has_declaration と同じ値とする（宣言の有無そのものを判定するため）

import re


# 先頭の BOM を任意で読み、<?xml 空白 ... ?> の形を先頭から探す正規表現
_DECLARATION_PATTERN = re.compile(r"\ufeff?<\?xml\s[\s\S]*?\?>")


# {"責務":{"xml_declaration_check":"XML の先頭に宣言（<?xml ... ?>）があるかを確かめる"},
#  "処理":["文字列か、空でないかを確かめる","先頭（任意の BOM の後ろ）から宣言の形を照合する","一致すれば宣言ありとする"],
#  "引数":{"text":"検査する XML の文字列"},
#  "戻り値":{"ok":"宣言があれば真（has_declaration と同じ）","has_declaration":"先頭に宣言があれば真"},
#  "副作用":"なし",
#  "エラー":["text が文字列でないときは TypeError","text が空文字列のときは ValueError"],
#  "補足":["宣言が先頭以外にあるものは宣言なしとする"]}
def xml_declaration_check(text):
    if not isinstance(text, str):
        raise TypeError("text は文字列で指定してください")
    if text == "":
        raise ValueError("text は空にできません")

    has_declaration = _DECLARATION_PATTERN.match(text) is not None
    return {"ok": has_declaration, "has_declaration": has_declaration}
