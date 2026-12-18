# 判断: 純粋関数。副作用なし。


# {"責務": "語彙数が 1 以上 500000 以下かを検査する", "処理": "語彙数が範囲内なら ok、範囲外なら problems に「語彙数が範囲外」を入れる。0 以下も範囲外として扱う", "引数": {"vocab_size": "語彙数。int（1 以上を想定するが、範囲外は problems で返す）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "vocab_size が int でない（bool を含む）"}}
def neo_vocab_size_check_u8917(vocab_size: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(vocab_size, bool) or not isinstance(vocab_size, int):
        raise TypeError("vocab_size は int で指定してください")
    # 1 以上 500000 以下の範囲を確認する（範囲外は問題として返す）
    if 1 <= vocab_size <= 500000:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["語彙数が範囲外"]}
