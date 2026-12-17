# 判断: 画像の枚数は int のみ受け付け、bool は TypeError とする。範囲外は仕様どおり例外ではなく {ok, problems} で返す。


# {"責務": "添付画像の枚数が上限の範囲内かを検査する", "処理": "枚数が 0 以上 10 以下なら ok を返し、外れていれば問題を一つ返す", "引数": {"count": "添付画像の枚数（int, bool 不可）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の検査結果", "エラー": {"TypeError": "count が int でない（bool を含む）"}}
def image_attach_limit_check(count: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 枚数が 0 以上 10 以下かを確認する
    if 0 <= count <= 10:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["画像の枚数が範囲外"]}
