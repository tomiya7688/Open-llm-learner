# 判断: 純粋関数。副作用なし。


# {"責務": "画像の解像度を表示用の文字列にする", "処理": "幅と高さが 1 以上であることを確かめ、「幅×高さ」の文字列にする", "引数": {"width": "幅（int）", "height": "高さ（int）"}, "戻り値": "「幅×高さ」の文字列（str）", "エラー": {"TypeError": "int 以外、または bool", "ValueError": "0 以下の時"}}
def neo_chat_image_resolution_text(width: int, height: int) -> str:
    # 型違いは型エラーにする
    for name, value in (("width", width), ("height", height)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
    # 0 以下の解像度は値エラーにする
    if width <= 0 or height <= 0:
        raise ValueError("width と height は 1 以上にしてください")
    # 幅×高さの形で返す
    return f"{width}×{height}"
