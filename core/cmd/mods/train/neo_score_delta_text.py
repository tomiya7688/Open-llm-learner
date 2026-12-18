# 判断: 差は curr から prev を引いた値とし、符号付きの小数 3 桁で書く。NaN や無限大は表示が意味を持たないため ValueError とする。
import math


# {"責務": "前回と今回の評価値の差を符号付き小数 3 桁の文字列にする", "処理": "curr から prev を引いた差を符号付きで小数 3 桁に整形する", "引数": {"prev": "前回の評価値（float。int も可）", "curr": "今回の評価値（float。int も可）"}, "戻り値": "例 +0.012 や -0.004 の形の文字列", "エラー": {"TypeError": "prev または curr が数値でない（bool を含む）", "ValueError": "prev または curr が有限でない（NaN や無限大）"}}
def neo_score_delta_text(prev: float, curr: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(prev, bool) or not isinstance(prev, (int, float)):
        raise TypeError("prev は数値で指定してください")
    if isinstance(curr, bool) or not isinstance(curr, (int, float)):
        raise TypeError("curr は数値で指定してください")
    # 有限な値だけを受け付ける
    if not math.isfinite(prev) or not math.isfinite(curr):
        raise ValueError("prev と curr は有限な値である必要があります")
    # 差を符号付きの小数 3 桁にする
    return f"{curr - prev:+.3f}"
