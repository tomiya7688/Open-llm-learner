# 雛形の本文の段落分け（第十四陣・U4144）。templates.TEMPLATES の雛形の本文を、空行で区切った段落の一覧にする。外部へ通信せず、ファイルも書かない。
# {"責務":{"template_paragraphs":"雛形の名前から本文を取り出し、空行で区切った段落の一覧にする"},
#  "処理":["名前が文字列で、雛形の一覧にあるか調べ、無ければ ValueError","本文を空行（空白だけの行を含む）で区切る","各段落の前後の空白を取り除き、空の段落は捨てる"],
#  "引数":{"name":"雛形の名前（templates.TEMPLATES のキー）"},
#  "戻り値":{"型":"list","内容":"段落（str）の一覧。本文の順を保つ"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"ValueError":"名前が文字列でない時、名前が雛形の一覧に無い時"}}
import re

import templates

# 段落を区切る空行の形（改行、空白や全角空白だけの行、改行）
_BLANK_LINE_RE = re.compile(r"\n[ \t　]*\n")


def template_paragraphs(name):
    # 名前が文字列で、雛形の一覧にあるかを確かめる
    if not isinstance(name, str) or name not in templates.TEMPLATES:
        raise ValueError("雛形の名前が一覧にありません: %r" % (name,))

    body = templates.TEMPLATES[name]["body"]

    # 空行で本文を区切り、各段落の前後の空白を取り除く
    paragraphs = []
    for part in _BLANK_LINE_RE.split(body):
        text = part.strip()
        # 空の段落は含めない
        if text:
            paragraphs.append(text)
    return paragraphs
