# 文書の比較（差分の表示）（U1905）。2 つの文書を行単位で比べ、同じ・追加・削除の行の列を返す。
# {"責務":{"diff_lines":"旧文書と新文書の行の差分を、表示に使える順の列にする"},
#  "処理":["改行コードの CRLF を LF に揃えてから行に分ける","difflib.SequenceMatcher で行の対応を求める","置換は削除の行の後に追加の行を並べる"],
#  "補足":["標準ライブラリの difflib だけを使う","文書の末尾の改行は行の数に数えない"]}

import difflib

KINDS = ("same", "add", "del")  # 行の種類。same は両方にある行、add は新文書だけ、del は旧文書だけ


# {"責務":{"_split_lines":"文書を行の列に分ける（CRLF と LF は同じ区切りとして扱う）"},
#  "引数":{"text":"文書の文字列"},
#  "戻り値":"行の文字列のリスト。空の文書は空のリスト",
#  "補足":["末尾の改行で空の行を作らない","CR だけの改行は区切りにしない"]}
def _split_lines(text):
    # 改行コードを LF に揃える。CRLF を先に置き換えないと CR が行の末尾に残る
    normalized = text.replace("\r\n", "\n")
    if normalized == "":
        # 空の文書は行を持たない
        return []
    lines = normalized.split("\n")
    if normalized.endswith("\n"):
        # 末尾の改行の後ろは行ではないので捨てる
        lines.pop()
    return lines


# {"責務":{"diff_lines":"旧文書と新文書の行の差分を、同じ・追加・削除の行の列にする"},
#  "引数":{"old":"旧文書の文字列","new":"新文書の文字列"},
#  "戻り値":"[{\"kind\": \"same\"|\"add\"|\"del\", \"text\": 行の文字列}, ...] の列。旧文書の順と新文書の順を保つ",
#  "エラー":{"TypeError":"old または new が文字列でない"},
#  "補足":["同じ行が両方にある時は same、置換の時は del の後に add を並べる","CRLF と LF の違いだけの行は same になる"]}
def diff_lines(old, new):
    if not isinstance(old, str) or not isinstance(new, str):
        raise TypeError("diff_lines には文字列を渡してください")
    old_lines = _split_lines(old)
    new_lines = _split_lines(new)
    # 行の対応を求める。autojunk を切り、長い文書でも同じ行を取り逃がさない
    matcher = difflib.SequenceMatcher(None, old_lines, new_lines, autojunk=False)
    result = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            # 両方に同じ行がある
            result.extend({"kind": "same", "text": line} for line in old_lines[i1:i2])
        elif tag == "delete":
            # 旧文書だけにある行
            result.extend({"kind": "del", "text": line} for line in old_lines[i1:i2])
        elif tag == "insert":
            # 新文書だけにある行
            result.extend({"kind": "add", "text": line} for line in new_lines[j1:j2])
        else:
            # replace: 旧の行を消し、新の行を足す
            result.extend({"kind": "del", "text": line} for line in old_lines[i1:i2])
            result.extend({"kind": "add", "text": line} for line in new_lines[j1:j2])
    return result
