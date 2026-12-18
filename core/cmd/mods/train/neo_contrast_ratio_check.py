# 判断: 比は (明るい方+0.05)÷(暗い方+0.05) で求め、4.5 以上を ok とする。輝度は 0〜1 の数値に限り、範囲外・非有限は ValueError とする。戻り値には比も含める。


# {"責務": "前景と背景の相対輝度からコントラスト比を求め、4.5 以上かを判定する", "処理": "2 つの輝度の大小を入れ替えて明るい方と暗い方を決め、(明るい方+0.05)÷(暗い方+0.05) を計算する。4.5 以上なら ok、未満なら problems に理由を入れる", "引数": {"fg": "前景の相対輝度（float、0〜1）", "bg": "背景の相対輝度（float、0〜1）"}, "戻り値": "{\"ok\": bool, \"ratio\": float, \"problems\": list[str]}", "エラー": {"TypeError": "fg または bg が数値でない（bool を含む）", "ValueError": "fg または bg が 0〜1 の範囲外、または有限でない"}}
def neo_contrast_ratio_check(fg: float, bg: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(fg, bool) or not isinstance(fg, (int, float)):
        raise TypeError("fg は数値で指定してください")
    if isinstance(bg, bool) or not isinstance(bg, (int, float)):
        raise TypeError("bg は数値で指定してください")
    # 値の範囲を確認する（非有限値は範囲の比較で弾かれないため先に判定する）
    if fg != fg or bg != bg or fg in (float("inf"), float("-inf")) or bg in (float("inf"), float("-inf")):
        raise ValueError("fg と bg は有限な値である必要があります")
    if fg < 0 or fg > 1 or bg < 0 or bg > 1:
        raise ValueError("fg と bg は 0 以上 1 以下である必要があります")
    # 明るい方と暗い方を決めて比を求める
    lighter = max(fg, bg)
    darker = min(fg, bg)
    ratio = (lighter + 0.05) / (darker + 0.05)
    # 4.5 以上なら ok、未満なら理由を返す
    if ratio >= 4.5:
        return {"ok": True, "ratio": ratio, "problems": []}
    return {"ok": False, "ratio": ratio, "problems": ["コントラスト比が 4.5 未満です"]}
