# 判断: 学習データの行に混じる制御文字と置換文字 U+FFFD を、行番号つきで報告する。タブ・改行・復帰は正常な文字として扱う。


# 制御文字のうち、テキストとして正常に使うもの（タブ・改行・復帰）
_ALLOWED_CONTROLS = {"\t", "\n", "\r"}
# 置換文字（文字化けの目印）
_REPLACEMENT_CHAR = "\ufffd"


# {
#   "責務": { "_describe_bad_chars": "1行の文字列から検出した不正文字を日本語の理由文にまとめる" },
#   "処理": [
#     "行の各文字を順に見て、除外対象でない制御文字（U+0000〜U+001F と U+007F）を集める",
#     "置換文字 U+FFFD があれば集める",
#     "見つかった文字を重複なく出現順に並べ、理由文にする"
#   ],
#   "引数": { "line": "検査する1行の文字列" },
#   "戻り値": { "reason": "見つかった不正文字の理由（日本語）。問題がなければ空文字" },
#   "フィールド": {},
#   "副作用": "なし",
#   "エラー": {},
#   "補足": ["タブ・改行・復帰は制御文字の検出から除く"]
# }
def _describe_bad_chars(line):
    # 出現順に重複なく集めるための一覧
    found = []
    for ch in line:
        code = ord(ch)
        # 制御文字（除外対象を除く）か置換文字なら記録する
        is_control = (code <= 0x1F or code == 0x7F) and ch not in _ALLOWED_CONTROLS
        is_replacement = ch == _REPLACEMENT_CHAR
        if (is_control or is_replacement) and ch not in found:
            found.append(ch)
    # 問題がなければ空文字を返す
    if not found:
        return ""
    # 見つかった文字を表示用の名前にして並べる
    parts = []
    for ch in found:
        if ch == _REPLACEMENT_CHAR:
            parts.append("置換文字 U+FFFD")
        else:
            parts.append("制御文字 U+%04X" % ord(ch))
    return "、".join(parts) + "を含む"


# {
#   "責務": { "find_bad_text": "学習データの各行を検査し、制御文字や置換文字を含む行を行番号と理由つきで返す" },
#   "処理": [
#     "引数が文字列の列（list）か検査し、違えば TypeError を出す",
#     "各要素が文字列か検査し、違えば TypeError を出す",
#     "1始まりの行番号ごとに不正文字を調べる",
#     "不正文字を含む行だけ {line, reason} の辞書にして出現順に集める"
#   ],
#   "引数": { "lines": "検査する行の一覧（各要素は文字列）" },
#   "戻り値": { "result": "[{\"line\": 行番号（1始まり）, \"reason\": 理由（日本語）}] の一覧。問題がなければ空の一覧" },
#   "フィールド": {},
#   "副作用": "なし（引数は書き換えない）",
#   "エラー": {
#     "TypeError": "lines が list でない、または要素に文字列でないものがある"
#   },
#   "補足": [
#     "タブ・改行・復帰は正常として扱う",
#     "1行に複数種類の不正文字があっても、その行は1件にまとめる"
#   ]
# }
def find_bad_text(lines):
    # 型の検査: 文字列の列であることを確かめる
    if not isinstance(lines, list):
        raise TypeError("lines は文字列の list である必要があります")
    for index, line in enumerate(lines, start=1):
        if not isinstance(line, str):
            raise TypeError("lines の %d 番目の要素が文字列ではありません" % index)
    # 行ごとに検査し、問題のある行だけを集める
    result = []
    for index, line in enumerate(lines, start=1):
        reason = _describe_bad_chars(line)
        if reason:
            result.append({"line": index, "reason": reason})
    return result
