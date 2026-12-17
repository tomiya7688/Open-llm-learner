# 判断: 正規化は NFKC を使い、全角英数字・全角空白を半角にそろえる（設計書 3 節の NFKC の指定）。
# 判断: 改行は LF にそろえ、行末の空白は取り除く。
# 判断: 行の先頭の字下げ（空白・タブ）は残す。コードの字下げを壊さないため。
# 判断: 行の途中の連続する空白・タブは 1 個の半角空白にまとめる。
# 判断: 連続する改行は 2 個（空行 1 行）までにする。全体の先頭と末尾の改行は取り除く。

import re
import unicodedata

# {
#   "責務": {"normalize_text_for_training": "学習前の文字列を NFKC 正規化し、空白を整理する"},
#   "処理": ["型を検査する", "NFKC で正規化する", "改行を LF にそろえる", "各行の字下げを残し、行の途中の空白をまとめる", "行末の空白を取り除く", "連続する改行を 2 個までにし、前後の改行を取り除く"],
#   "引数": {"text": "正規化する文字列"},
#   "戻り値": {"text": "正規化と空白整理の後の文字列"},
#   "エラー": {"TypeError": "text が文字列でない"},
#   "補足": ["設計書 3 節の戻り値は文字列だが、利用の統一のため辞書で返す"]
# }
def normalize_text_for_training(text):
    # 文字列以外は正規化できないので拒否する
    if not isinstance(text, str):
        raise TypeError("text は文字列である必要があります")
    # 互換文字（全角英数字・全角空白など）を標準の形にそろえる
    normalized = unicodedata.normalize("NFKC", text)
    # 改行を LF にそろえる
    normalized = normalized.replace("\r\n", "\n").replace("\r", "\n")
    lines = []
    for line in normalized.split("\n"):
        # 先頭の字下げは残す
        indent = re.match(r"[ \t]*", line).group(0)
        body = line[len(indent):]
        # 本文の空白をまとめ、行末の空白を取り除く
        body = re.sub(r"[ \t]+", " ", body).rstrip(" \t")
        # 本文が空なら字下げも捨てて空行にする
        lines.append(indent + body if body else "")
    result = "\n".join(lines)
    # 3 行以上の連続した空行は 2 行にまとめる
    result = re.sub(r"\n{3,}", "\n\n", result)
    # 全体の先頭と末尾の空行を取り除く
    result = result.strip("\n")
    return {"text": result}
