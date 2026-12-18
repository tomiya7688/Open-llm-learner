# 判断: top_p は int と float を数値として受け、bool は数値として扱わない。0 は範囲外とし、範囲外は例外にせず problems に理由を入れて返す。
import math


# {"責務": "top_p（float）が 0 より大きく 1 以下かを確認する", "処理": "型を確認し、範囲内なら ok、範囲外または有限でない値なら problems に理由を入れる", "引数": {"value": "top_p。int または float（bool は不可）"}, "戻り値": {"ok": "範囲内なら true", "problems": "問題の文字列のリスト"}, "エラー": {"TypeError": "value が数値でない、または bool である"}}
def check_top_p(value):
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("value は数値で指定してください")
    problems = []
    # NaN と無限大は範囲外として扱う
    if not math.isfinite(value):
        problems.append("top_p は有限な値である必要があります")
    # 0 より大きく 1 以下の範囲を確認する（0 は含まない）
    elif value <= 0 or value > 1:
        problems.append("top_p は 0 より大きく 1 以下である必要があります")
    return {"ok": not problems, "problems": problems}
