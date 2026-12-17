# 判断: 縦横比は 0.25 以上 4.0 以下を正常とする。割り算の誤差で境界がずれないよう、両辺を掛けて割り算なしで比べる。
MIN_RATIO_TIMES = 1  # 縦横比の下限の分子（幅 ÷ 高さ ≥ 1 ÷ 4）
MAX_RATIO_TIMES = 4  # 縦横比の上限（幅 ÷ 高さ ≤ 4）


# {"責務": "画像の縦横比が許容範囲にあるかを検査する", "処理": "bool と int 以外を型で弾き、1 以上を確認してから、幅と高さを掛けて 0.25 以上 4.0 以下かを比べる", "引数": {"width": "画像の幅（ピクセル）。1 以上の int", "height": "画像の高さ（ピクセル）。1 以上の int"}, "戻り値": "ok（真偽値）と problems（問題の文字列の一覧）を持つ辞書", "エラー": {"TypeError": "width または height が int でない、または bool", "ValueError": "width または height が 1 未満"}}
def check_image_ratio(width: int, height: int) -> dict:
    # 先に両方の型を確認する（bool は int の一種だが画像の寸法としては扱わない）
    for name, value in (("width", width), ("height", height)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
    # 寸法は 1 以上である必要がある
    for name, value in (("width", width), ("height", height)):
        if value < 1:
            raise ValueError(f"{name} は 1 以上である必要があります")
    # 0.25 <= 幅 ÷ 高さ <= 4.0 は 高さ <= 4 × 幅 かつ 幅 <= 4 × 高さ と同じ
    if height > MAX_RATIO_TIMES * width or width > MAX_RATIO_TIMES * height:
        return {"ok": False, "problems": ["縦横比が範囲外"]}
    return {"ok": True, "problems": []}
