# 判断: 対応する画像形式は png・jpg・jpeg・webp に限り、他は例外ではなく問題の一覧で知らせる。
_ALLOWED_EXTS = ("png", "jpg", "jpeg", "webp")


# {"責務": "画像の拡張子が対応形式かを検査する", "処理": "先頭の . を外し小文字にしてから png・jpg・jpeg・webp と照合する。対応外なら problems に「未対応の画像形式」を入れる", "引数": {"ext": "拡張子。例 png、.PNG。str"}, "戻り値": "{\"ok\": 対応形式なら true, \"problems\": 問題の文字列のリスト}", "エラー": {"TypeError": "ext が str でない"}}
def image_ext_check(ext: str) -> dict:
    # 型を先に確認する
    if not isinstance(ext, str):
        raise TypeError("ext は str で指定してください")
    # 先頭の . を一つだけ外し、大文字を小文字にそろえる
    normalized = ext[1:] if ext.startswith(".") else ext
    normalized = normalized.lower()
    # 対応形式なら問題なし、それ以外は問題を一件返す
    if normalized in _ALLOWED_EXTS:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["未対応の画像形式"]}
