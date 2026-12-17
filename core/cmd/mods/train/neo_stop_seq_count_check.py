# 判断: 停止列の件数は 0 以上 8 以下を適合とする。範囲外は例外にせず problems を返す。bool は整数として扱わず TypeError とする。


# {"責務": {"stop_seq_count_check": "停止列の件数が 0 以上 8 以下かを確かめ、{ok, problems} の形で返す"}, "処理": ["count の型を確かめる（bool を含む）", "count が 0 以上 8 以下か確かめる", "適合なら problems を空にし、外れていれば範囲外の問題を 1 件入れて返す"], "引数": {"count": "停止列の件数の int（bool 不可）"}, "戻り値": {"辞書": "{\"ok\": bool, \"problems\": list[str]} の形の検査結果"}, "エラー": {"TypeError": "count が int でない（bool を含む）"}}
def stop_seq_count_check(count: int) -> dict:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 0 以上 8 以下なら適合とする
    if 0 <= count <= 8:
        return {"ok": True, "problems": []}
    # 外れていれば問題を 1 件入れて返す
    return {"ok": False, "problems": ["停止列の件数が範囲外"]}
