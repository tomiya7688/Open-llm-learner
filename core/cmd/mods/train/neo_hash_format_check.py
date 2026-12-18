# 判断: 純粋関数。副作用なし。64 桁の小文字 16 進数かを 1 文字ずつ確かめ、正規表現は使わない。

# 許される文字（小文字の 16 進数のみ）
_HEX_LOWER = "0123456789abcdef"


# {"責務": "ハッシュの文字列が 64 桁の小文字の 16 進数かを検査する", "処理": "長さが 64 で、すべての文字が小文字の 16 進数字なら ok。そうでなければ problems に「ハッシュの形式が違う」を入れる", "引数": {"digest": "検査するハッシュ。str"}, "戻り値": "{\"ok\": bool, \"problems\": [str]}", "エラー": {"TypeError": "digest が str でない"}}
def neo_hash_format_check(digest: str) -> dict:
    # 型を先に確認する
    if not isinstance(digest, str):
        raise TypeError("digest は str で指定してください")
    # 長さと文字の種類を確かめる
    if len(digest) == 64 and all(ch in _HEX_LOWER for ch in digest):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["ハッシュの形式が違う"]}
