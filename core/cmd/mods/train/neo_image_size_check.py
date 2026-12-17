# 判断: 幅と高さは int のみ受け付け、bool・float は TypeError。範囲外（1 未満・8192 超）は ValueError ではなく problems に入れ、ok を False にする。text は両方とも範囲内の時だけ作り、範囲外は空文字にする。
MIN_SIDE = 1
MAX_SIDE = 8192


# {"責務": "画像の幅と高さが許容範囲にあるかを検査し、表示用の寸法文字列を作る", "処理": "幅と高さをそれぞれ 1〜8192 の範囲で確認し、範囲外の辺を problems に追加する。両方が範囲内なら「幅×高さ」の文字列を作る", "引数": {"width": "幅のピクセル数。1〜8192 の int（bool は不可）", "height": "高さのピクセル数。1〜8192 の int（bool は不可）"}, "戻り値": "{\"ok\": bool, \"problems\": [str], \"text\": str} の dict。text は「1024×768」の形、範囲外なら空文字", "エラー": {"TypeError": "width または height が int でない（bool を含む）"}}
def image_size_check(width: int, height: int) -> dict:
    # 両方の型を先に確認する（bool は int の一種なので、個別に弾く）
    for name, value in (("width", width), ("height", height)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
    # 各辺を独立に確認する。どちらが範囲外かを利用者が分かるように、辺ごとに問題を記録する
    problems = []
    for label, value in (("幅", width), ("高さ", height)):
        if not MIN_SIDE <= value <= MAX_SIDE:
            problems.append(f"{label} は {MIN_SIDE} 以上 {MAX_SIDE} 以下にしてください")
    if problems:
        # 範囲外の寸法は表示しないため text は空にする（不正な寸法を画面に出さないため）
        return {"ok": False, "problems": problems, "text": ""}
    # 寸法の区切りは全角の「×」にする（表示用の文字列）
    return {"ok": True, "problems": [], "text": f"{width}×{height}"}
