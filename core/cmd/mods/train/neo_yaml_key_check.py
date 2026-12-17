# 判断: キー名は英字で始まり、以降は英数字と「_」だけを許す。英字は ASCII の a-z と A-Z に限り、全角や他言語の文字は不正とする。
import re

# 先頭は ASCII 英字、続けて ASCII の英数字と「_」だけを許す正規表現
_KEY_PATTERN = re.compile(r"[A-Za-z][A-Za-z0-9_]*")


# {"責務": "YAML のキー名が使える形か確かめる", "処理": "key が str であることを確かめ、英字で始まり英数字と「_」だけなら ok、他なら problems 付きの失敗を返す", "引数": {"key": "キー名（str）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]}", "エラー": {"TypeError": "key が str でない"}}
def neo_yaml_key_check(key: str) -> dict:
    # 型を先に確認する
    if not isinstance(key, str):
        raise TypeError("key は str で指定してください")
    # 全体一致で判定する（末尾の改行などを許さない）
    if _KEY_PATTERN.fullmatch(key):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["キー名が不正"]}
