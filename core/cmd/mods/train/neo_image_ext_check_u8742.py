# 判断: 拡張子は大小を区別せず小文字にしてから照合する。前後の空白や先頭のドットは取り除かず、そのまま未対応として扱う。


# {"責務": "画像の拡張子が対応形式かを確認する", "処理": "ext を小文字にし、png・jpg・jpeg・webp・gif のいずれかなら ok、他は problems に「未対応の画像形式」を入れる", "引数": {"ext": "拡張子の文字列"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "ext が str でない"}}
def neo_image_ext_check_u8742(ext: str) -> dict:
    # 型を先に確認する
    if not isinstance(ext, str):
        raise TypeError("ext は str で指定してください")
    # 対応形式の一覧と小文字にした拡張子を照合する
    supported = ("png", "jpg", "jpeg", "webp", "gif")
    if ext.lower() in supported:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["未対応の画像形式"]}
