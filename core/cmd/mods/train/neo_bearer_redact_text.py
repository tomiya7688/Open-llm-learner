# 判断: "Bearer " の直後の空白でない連続（英数字と記号）を全て "***" に置き換える。大文字小文字は区別し、語の途中の一致は対象にしない。


import re

# 判断: 正規表現を一度だけ組み立てて使い回す
_BEARER_PATTERN = re.compile(r"Bearer \S+")


# {"責務": "文字列中の Bearer トークンを伏せる", "処理": "\"Bearer \" の後ろに続く空白でない連続を \"***\" に置換する。含まなければ入力をそのまま返す", "引数": {"text": "伏せる対象を含みうる文字列"}, "戻り値": "置換後の str（含まなければ同じ内容の str）", "エラー": {"TypeError": "text が str でない（bool を含む）"}}
def redact_bearer(text: str) -> str:
    # 型を先に確認する
    if isinstance(text, bool) or not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # "Bearer " の後ろのトークンだけを "***" に置き換える
    return _BEARER_PATTERN.sub("Bearer ***", text)
