# 判断: 値は 0.0 以上 1.0 以下に丸める。NaN は大小比較が成り立たず丸めようがないため ValueError にする。bool は数値として扱わず TypeError にする。


# {"責務": "割合の値を 0.0 から 1.0 の範囲に収める", "処理": "value が bool でない数値であることを確かめ、NaN なら ValueError にし、範囲外は端の値に丸めて float で返す", "引数": {"value": "割合（float）"}, "戻り値": "0.0 以上 1.0 以下の float", "エラー": {"TypeError": "value が数値でない（bool を含む）", "ValueError": "value が NaN"}}
import math


def neo_ratio_clamp(value: float) -> float:
    # 型を先に確認する（True を 1.0 として通さない）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("value は数値で指定してください")
    # NaN は比較できないため拒否する
    if isinstance(value, float) and math.isnan(value):
        raise ValueError("value は NaN にできません")
    # 下限と上限の間に収める
    return float(min(1.0, max(0.0, value)))
