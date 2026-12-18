# 判断: 温度は int と float を数値として受け、bool は数値として扱わない。範囲外は例外にせず problems に理由を入れて返す。
import math


# {"責務": "温度（float）が 0.0 以上 2.0 以下かを確認する", "処理": "型を確認し、範囲内なら ok、範囲外または有限でない値なら problems に理由を入れる", "引数": {"value": "温度。int または float（bool は不可）"}, "戻り値": {"ok": "範囲内なら true", "problems": "問題の文字列のリスト"}, "エラー": {"TypeError": "value が数値でない、または bool である"}}
def check_temperature(value):
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("value は数値で指定してください")
    problems = []
    # NaN と無限大は範囲外として扱う
    if not math.isfinite(value):
        problems.append("温度は有限な値である必要があります")
    # 0.0 以上 2.0 以下の範囲を確認する
    elif value < 0.0 or value > 2.0:
        problems.append("温度は 0.0 以上 2.0 以下である必要があります")
    return {"ok": not problems, "problems": problems}
