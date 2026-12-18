# 判断: 純粋関数。副作用なし。
# 形式の表示名は仕様どおり png・jpg・webp の 3 件のみ対応し、他は ValueError とする。

# 画像の形式から表示名への対応表
_IMAGE_FORMAT_LABELS = {"png": "PNG", "jpg": "JPEG", "webp": "WebP"}


# {"責務": "画像の形式を表示名にする", "処理": "png を PNG、jpg を JPEG、webp を WebP にして返す。他の値は ValueError", "引数": {"fmt": "画像の形式。str で png・jpg・webp のいずれか"}, "戻り値": "表示名の str", "エラー": {"TypeError": "fmt が str でない（bool を含む）", "ValueError": "png・jpg・webp 以外の値"}}
def neo_image_format_label(fmt: str) -> str:
    # 型を先に確認する（str 以外は受け付けない）
    if not isinstance(fmt, str):
        raise TypeError("fmt は str で指定してください")
    # 対応表に無い値は範囲外として拒否する
    if fmt not in _IMAGE_FORMAT_LABELS:
        raise ValueError("fmt は png・jpg・webp のいずれかである必要があります")
    return _IMAGE_FORMAT_LABELS[fmt]
