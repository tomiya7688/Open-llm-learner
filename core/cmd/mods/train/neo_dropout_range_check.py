# 判断: 純粋関数。副作用なし。
import math


# {"責務":"ドロップアウト率が許容範囲内かを検査する","処理":"rate が 0.0 以上 0.5 以下なら ok にする。範囲外なら problems に「ドロップアウト率の範囲外」を 1 件入れる","引数":{"rate":"ドロップアウト率。float（int も可、bool は不可）。有限な値"},"戻り値":"ok（bool）と problems（list[str]）を持つ辞書","エラー":{"TypeError":"rate が数値でない（bool を含む）","ValueError":"rate が有限な値でない（NaN や無限大）"}}
def neo_dropout_range_check(rate: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(rate, bool) or not isinstance(rate, (int, float)):
        raise TypeError("rate は数値で指定してください")
    # 値が有限かを確認する
    if isinstance(rate, float) and not math.isfinite(rate):
        raise ValueError("rate は有限な値である必要があります")
    # 0.0 以上 0.5 以下なら ok、範囲外なら問題を入れる
    if 0.0 <= rate <= 0.5:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["ドロップアウト率の範囲外"]}
