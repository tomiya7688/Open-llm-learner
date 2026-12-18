# 判断: 停止文字列は str のみ受け付ける。空や 64 文字超は仕様どおり ValueError ではなく problems に載せて返す。長さは文字数（len）で数える。


# {"責務": "停止文字列が使える形かを確認する", "処理": "str 型を確認し、空でなく長さが 64 以下なら ok、それ以外は problems に「停止文字列が不正」を入れて返す", "引数": {"stop": "停止文字列。str"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "stop が str でない"}}
def neo_stop_word_check(stop: str) -> dict:
    # 型を先に確認する
    if not isinstance(stop, str):
        raise TypeError("stop は str で指定してください")
    # 空または 64 文字を超える場合は不正とする
    if len(stop) == 0 or len(stop) > 64:
        return {"ok": False, "problems": ["停止文字列が不正"]}
    return {"ok": True, "problems": []}
