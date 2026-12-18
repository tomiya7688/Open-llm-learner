# 判断: 「空」は長さ 0 の文字列だけとし、空白だけの文字列は内容ありとして扱う（仕様どおり）。str 以外は TypeError とする。


# {"責務": "コピーする文字列に内容があるかを判定する", "処理": "text が空文字列でなければ ok を true にし、空なら problems に「コピーする内容がない」を入れる", "引数": {"text": "コピーする文字列。str"}, "戻り値": "{\"ok\": bool, \"problems\": [str]} の辞書", "エラー": {"TypeError": "text が str でない"}}
def neo_copy_ok_check(text: str) -> dict:
    # 型を先に確認する
    if not isinstance(text, str):
        raise TypeError("text は str で指定してください")
    # 空文字列なら問題を一つ入れて返す
    if len(text) == 0:
        return {"ok": False, "problems": ["コピーする内容がない"]}
    return {"ok": True, "problems": []}
