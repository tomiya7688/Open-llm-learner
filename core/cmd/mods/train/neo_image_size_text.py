# 判断: 幅と高さは bool を含まない int のみ受け付け、1 未満は ValueError とする。表示は「W×H」の形にする。
# {"責務": "画像の幅と高さを「W×H」の一行文字列にする", "処理": "幅と高さの型と範囲を確認し、「幅×高さ」の形で連結する", "引数": {"width": "幅。1 以上の int（bool は不可）", "height": "高さ。1 以上の int（bool は不可）"}, "戻り値": "「W×H」の形の文字列", "エラー": {"TypeError": "width または height が int でない、または bool である", "ValueError": "width または height が 1 未満である"}}
def image_size_text(width, height):
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(width, bool) or not isinstance(width, int):
        raise TypeError("width は int で指定してください")
    if isinstance(height, bool) or not isinstance(height, int):
        raise TypeError("height は int で指定してください")
    # 範囲を確認する（1 以上）
    if width < 1:
        raise ValueError("width は 1 以上である必要があります")
    if height < 1:
        raise ValueError("height は 1 以上である必要があります")
    # 区切りは乗算記号（×）を使う
    return f"{width}×{height}"
