# 判断: 純粋関数。副作用なし。


# {"責務": "層の数が 1 以上 128 以下かを検査する", "処理": "層数が範囲内なら ok、範囲外なら problems に「層数が範囲外」を入れる。0 以下も範囲外として扱う", "引数": {"layer_count": "層の数。int（範囲外は problems で返す）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "layer_count が int でない（bool を含む）"}}
def neo_layer_count_check_u8919(layer_count: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(layer_count, bool) or not isinstance(layer_count, int):
        raise TypeError("layer_count は int で指定してください")
    # 1 以上 128 以下の範囲を確認する（範囲外は問題として返す）
    if 1 <= layer_count <= 128:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["層数が範囲外"]}
