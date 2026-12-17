# 判断: 退避モードは none・cpu・disk の三種類に限る。未知の値は例外にせず problems で返し、設定検査の結果として扱えるようにする。
# {"責務": "退避モード名が対応する値かを検査する", "処理": "none・cpu・disk のいずれかなら ok を真にし、それ以外は未知の退避モードとして problems に一件入れる", "引数": {"mode": "退避モード名。str"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "mode が str でない（bool を含む）"}, "補足": "大文字や前後の空白は受け付けない。"}
_KNOWN_MODES = ("none", "cpu", "disk")


def neo_offload_mode_check(mode: str) -> dict:
    # 型を先に確認する（str 以外は受け付けない）
    if not isinstance(mode, str):
        raise TypeError("mode は str で指定してください")
    # 既知の退避モードなら問題なし、それ以外は未知として返す
    if mode in _KNOWN_MODES:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["未知の退避モード"]}
