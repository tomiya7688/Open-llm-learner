# 判断: 数値は識別子と区別して number とし、識別子・数値・空白に当てはまらない1字は symbol の1トークンとする。
import re

# 字句の並び: 識別子（文字またはアンダースコアで始まる）、数値（小数点つき可）、空白の連続、それ以外の1字
_TOKEN_PATTERN = re.compile(
    r"(?P<identifier>[^\W\d]\w*)|(?P<number>\d+(?:\.\d+)?)|(?P<space>\s+)|(?P<symbol>.)",
    re.DOTALL,
)


# {
#   "責務": { "code_token_split": "文字列を識別子・数値・空白・記号の列に分ける簡易の字句分割を行う" },
#   "処理": [
#     "入力が文字列か検査する",
#     "字句パターンを先頭から順に当てて全体を走査する",
#     "当たった種類名と文字列を1トークンとして並べる"
#   ],
#   "引数": { "text": "分割する文字列（空文字も可）" },
#   "戻り値": { "result": "{ \"tokens\": [ { \"type\": 種類名, \"text\": 文字列 } ] } の形の辞書" },
#   "エラー": { "TypeError": "text が文字列でない" },
#   "補足": [
#     "純粋な関数で、外部接続もファイル I/O も行わない",
#     "空の入力は tokens が空の辞書を返す"
#   ]
# }
def code_token_split(text):
    # 型の検査: 文字列以外は字句に分けられないので例外にする
    if not isinstance(text, str):
        raise TypeError("text は文字列である必要があります")
    tokens = []
    # 字句パターンで順に当て、当たった群の名前を種類にする
    for match in _TOKEN_PATTERN.finditer(text):
        kind = match.lastgroup
        tokens.append({"type": kind, "text": match.group(kind)})
    return {"tokens": tokens}
