# 判断: 純粋関数。副作用なし。


# {"責務": "画像の解像度が許容範囲にあるかを検査する", "処理": "幅と高さがどちらも 1 以上 8192 以下なら ok にし、範囲外の項目を problems に入れる", "引数": {"width": "幅（int）", "height": "高さ（int）"}, "戻り値": {"ok": "範囲内なら true（bool）", "problems": "範囲外の説明の一覧（list[str]）"}, "エラー": {"TypeError": "int 以外、または bool"}}
def neo_chat_image_resolution_check(width: int, height: int) -> dict:
    # 型違いは検査せずに型エラーにする
    for name, value in (("width", width), ("height", height)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
    # 範囲外の項目を集める
    problems = []
    for name, value in (("width", width), ("height", height)):
        if value < 1 or value > 8192:
            problems.append(f"{name} は 1 以上 8192 以下にしてください")
    return {"ok": len(problems) == 0, "problems": problems}
