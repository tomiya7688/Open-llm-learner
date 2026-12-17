# 判断: インデント幅は 1 以上 8 以下を許可する。bool は int の一種だが数値として扱わず TypeError にする。範囲外は例外ではなく {ok, problems} で返す。


# {"責務": "JSON 出力のインデント幅が許容範囲か確かめる", "処理": "indent が bool でない int であることを確かめ、1 以上 8 以下なら ok、外れていれば problems 付きの失敗を返す", "引数": {"indent": "インデント幅（int）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]}", "エラー": {"TypeError": "indent が int でない（bool を含む）"}}
def neo_json_indent_check(indent: int) -> dict:
    # 型を先に確認する（True を 1 として通さない）
    if isinstance(indent, bool) or not isinstance(indent, int):
        raise TypeError("indent は int で指定してください")
    # 範囲内なら問題なし、範囲外なら理由を一件返す
    if 1 <= indent <= 8:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["インデント幅が範囲外"]}
