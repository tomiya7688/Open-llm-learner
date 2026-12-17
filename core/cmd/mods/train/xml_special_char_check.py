# 判断: 生の & は、有効な実体参照（&名前;・&#数字;・&#x16進;）で覆われない & とする。生の < は、有効な CDATA・コメント・処理命令・タグで覆われない < とする。空の文字列は ok とする。
import re

# 有効な XML の記号の並び（CDATA・コメント・処理命令・タグ・実体参照）を先頭から順に拾う正規表現
_VALID_MARKUP = re.compile(
    r"<!\[CDATA\[.*?\]\]>"
    r"|<!--.*?-->"
    r"|<\?.*?\?>"
    r"|</?[A-Za-z_][\w.\-:]*(?:\s[^<>]*)?/?>"
    r"|&(?:[A-Za-z_][\w.\-]*|#[0-9]+|#x[0-9A-Fa-f]+);",
    re.DOTALL,
)
# 検査の対象にする記号
_SPECIAL = "&<"


# {
#   "責務": {"xml_special_char_check": "XML として壊れる生の & と < の位置を検査する"},
#   "処理": [
#     "入力が文字列であることを確かめる",
#     "有効な XML の記号の範囲を覆う印を付ける",
#     "覆われていない & と < を位置つきで集める",
#     "一覧が空なら ok、空でなければ invalid と判定する"
#   ],
#   "引数": {"text": "検査する文字列（XML の断片でもよい）"},
#   "戻り値": {
#     "verdict": "ok（生の特殊文字なし）か invalid（生の特殊文字あり）",
#     "issues": "生の特殊文字の一覧。各要素は char（& か <）と index（0 始まりの位置）"
#   },
#   "エラー": {"TypeError": "text が文字列でない"},
#   "補足": ["空の文字列は ok を返す"]
# }
def xml_special_char_check(text):
    # 入力が文字列でなければ拒否する
    if not isinstance(text, str):
        raise TypeError("text は文字列である必要があります")

    # 有効な記号で覆われた位置を 1、それ以外を 0 とする印
    covered = bytearray(len(text))
    for m in _VALID_MARKUP.finditer(text):
        # 一致した範囲の全ての位置を覆われたものとして印を付ける
        covered[m.start():m.end()] = b"\x01" * (m.end() - m.start())

    # 覆われていない & と < を位置つきで集める
    issues = []
    for i, ch in enumerate(text):
        if ch in _SPECIAL and covered[i] == 0:
            issues.append({"char": ch, "index": i})

    # 生の特殊文字が無ければ ok、あれば invalid とする
    verdict = "ok" if not issues else "invalid"
    return {"verdict": verdict, "issues": issues}
