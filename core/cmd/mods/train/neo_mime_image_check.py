# 判断: MIME 種別は str のみ受け付け、大文字小文字の揺れは扱わず仕様どおり完全一致で判定する。他の型は TypeError とする。


# {"責務": "画像の MIME 種別が対応済みの種類かを検査する", "処理": "image/png・image/jpeg・image/webp のいずれかに完全一致すれば ok を返し、他は問題を一つ返す", "引数": {"mime": "MIME 種別（str）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の検査結果", "エラー": {"TypeError": "mime が str でない"}}
def mime_image_check(mime: str) -> dict:
    # 型を先に確認する
    if not isinstance(mime, str):
        raise TypeError("mime は str で指定してください")
    # 対応済みの画像種別と完全一致するかを確認する
    if mime in ("image/png", "image/jpeg", "image/webp"):
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["画像の種別が未対応"]}
