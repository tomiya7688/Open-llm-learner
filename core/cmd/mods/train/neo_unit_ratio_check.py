# 判断: 割合は 0.0 以上 1.0 以下の有限な数だけを正常とする。NaN・無限大・範囲外は例外にせず problems に入れる。型違い（bool を含む）は TypeError とする。
import math

# 割合の下限と上限。両端を含む
LOW = 0.0
HIGH = 1.0


# {"責務": "割合が 0.0 以上 1.0 以下の有限な数かを検査する", "処理": "型を確認し、NaN・無限大・範囲外を problems に列挙して ok を決める", "引数": {"ratio": "割合の float（int も可）。bool は不可"}, "戻り値": "{\"ok\": 問題が無ければ True, \"problems\": 問題の説明文の list}", "エラー": {"TypeError": "ratio が int・float 以外（bool を含む）"}}
def unit_ratio_check(ratio: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)):
        raise TypeError("ratio は数値で指定してください")
    problems = _collect_problems(ratio)
    # 問題の有無だけを ok に反映する。検査結果として返すため、ここでは例外を投げない
    return {"ok": not problems, "problems": problems}


# 内部用: 値の問題点を説明文の list にする。問題が無ければ空の list
def _collect_problems(ratio: float) -> list:
    # NaN は大小比較が常に False になるため、範囲判定より先に別扱いにする
    if isinstance(ratio, float) and math.isnan(ratio):
        return ["ratio が NaN です"]
    # 無限大は有限な割合ではないので、範囲外とは別の説明を付ける
    if isinstance(ratio, float) and math.isinf(ratio):
        return ["ratio が無限大です"]
    # 範囲外の値は、どの境界を外れたかが分かる文を返す
    if ratio < LOW:
        return [f"ratio {ratio} は下限 {LOW} 未満です"]
    if ratio > HIGH:
        return [f"ratio {ratio} は上限 {HIGH} を超えています"]
    return []
