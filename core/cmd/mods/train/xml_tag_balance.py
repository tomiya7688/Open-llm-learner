#!/usr/bin/env python3
# XML・HTML のタグの開始と終了の対応を検査する純粋な関数（構造化言語の学習前検査）。外部への通信やファイル I/O はしない。標準ライブラリの re のみ。
# 判断: 空要素タグ（<br/> や <x />）は対応を求めず、void 要素（<br> など）は特別扱いせず開始タグとして数える
# 判断: コメント・CDATA・処理命令・DOCTYPE は空白に置き換えて読まない（位置は元の文字列と揃える）
# 判断: 閉じ忘れは最初に開いたままのタグの位置を返す（大文字と小文字は区別する）

import re

# 読まないもの（コメント・CDATA・処理命令・DOCTYPE）
_SKIP = re.compile(r"<!--.*?-->|<!\[CDATA\[.*?\]\]>|<\?.*?\?>|<!DOCTYPE[^>]*>", re.DOTALL)
# タグの形: 名前、引用符の中の「>」を含む属性、末尾の「/」（空要素）を読む
_TAG = re.compile(r"""<(/?)([A-Za-z_][\w:.\-]*)(?:"[^"]*"|'[^']*'|[^'">])*?(/?)>""")


# {"責務":{"_ng":"不一致の結果の辞書を作る"},
#  "引数":{"pos":"不一致のタグの位置","name":"不一致のタグの名前","reason":"不一致の理由"},
#  "戻り値":{"判定":"不一致","位置":"0 始まりの文字位置","名前":"タグの名前","理由":"不一致の理由"}}
def _ng(pos, name, reason):
    return {"判定": "不一致", "位置": pos, "名前": name, "理由": reason}


# {"責務":{"xml_tag_balance":"XML・HTML のタグの対応を検査し、最初の不一致の位置を返す"},
#  "処理":["文字列か確かめる","コメント・CDATA・処理命令・DOCTYPE を同じ長さの空白に置き換える","タグを先頭から読み、開始タグはスタックに積み、空要素タグは数えるだけにする","閉じタグは直前の開始タグと名前が一致するか確かめる","対応しない閉じタグ、開始タグのない閉じタグで不一致を返す","終わりにスタックが残れば、最初に開いたままのタグの位置で不一致を返す"],
#  "引数":{"text":"検査する XML・HTML の文字列"},
#  "戻り値":{"判定":"一致または不一致","位置":"最初の不一致の 0 始まり位置（一致なら None）","名前":"不一致のタグ名（一致なら None）","タグ数":"読んだタグの数（空要素を含む）","理由":"判定の理由の文言"},
#  "エラー":"text が文字列でないときは ValueError",
#  "補足":["タグが一つも無い文字列は一致（タグ数 0）とする","空の文字列は一致とする"]}
def xml_tag_balance(text):
    if not isinstance(text, str):
        raise ValueError("text は文字列で指定してください")

    # 読まない部分を空白に置き換え、位置を元の文字列と揃える
    cleaned = _SKIP.sub(lambda m: " " * len(m.group(0)), text)

    stack = []
    tag_count = 0
    for m in _TAG.finditer(cleaned):
        closing = m.group(1) == "/"
        name = m.group(2)
        self_closing = m.group(3) == "/"
        pos = m.start()
        tag_count += 1

        if closing:
            # 開始タグの無い閉じタグは、その位置で不一致
            if not stack:
                return _ng(pos, name, "閉じタグに対応する開始タグがない")
            _, top = stack[-1]
            if top != name:
                return _ng(pos, name, "開始タグ " + top + " と対応しない")
            stack.pop()
        elif not self_closing:
            stack.append((pos, name))

    # 閉じられずに残ったタグは、最初に開いたものの位置で不一致
    if stack:
        pos, name = stack[0]
        return _ng(pos, name, "閉じタグがない")

    return {"判定": "一致", "位置": None, "名前": None, "タグ数": tag_count, "理由": "タグは対応している"}
