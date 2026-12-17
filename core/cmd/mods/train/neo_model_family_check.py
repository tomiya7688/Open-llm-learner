# 判断: 系統名は小文字で完全一致のみ許可する。未知の系統は例外にせず problems で返し、呼び出し側が表示を決められるようにする。
# {"責務": "モデル系統名が対応する系統かを検査する", "処理": "系統名が transformer・gru・ngram・hybrid のいずれかなら ok を真にし、それ以外は未知の系統として problems に一件入れる", "引数": {"name": "系統名。str"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "name が str でない（bool を含む）"}, "補足": "大文字や前後の空白は受け付けない。"}
_KNOWN_FAMILIES = ("transformer", "gru", "ngram", "hybrid")


def neo_model_family_check(name: str) -> dict:
    # 型を先に確認する（str 以外は受け付けない）
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 既知の系統なら問題なし、それ以外は未知として返す
    if name in _KNOWN_FAMILIES:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["未知の系統"]}
