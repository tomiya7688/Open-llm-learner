# 判断: 純粋関数。副作用なし。
import math


# {"責務": "語彙の被覆率を日本語の表示文字列にする", "処理": "被覆率を百分率にし、小数 1 桁に四捨五入して「被覆 NN.N%」の形で返す", "引数": {"coverage": "被覆率（float または int）。0 以上 1 以下の有限な値"}, "戻り値": "「被覆 NN.N%」の形の文字列", "エラー": {"TypeError": "coverage が数値でない（bool を含む）", "ValueError": "coverage が有限でない、または 0 未満・1 より大きい"}}
def neo_vocab_coverage_text(coverage: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(coverage, bool) or not isinstance(coverage, (int, float)):
        raise TypeError("coverage は数値で指定してください")
    # 値の範囲を確認する
    if isinstance(coverage, float) and not math.isfinite(coverage):
        raise ValueError("coverage は有限な値である必要があります")
    if coverage < 0 or coverage > 1:
        raise ValueError("coverage は 0 以上 1 以下である必要があります")
    # 百分率の小数 1 桁（十分の一の単位）に、.5 を切り上げて丸める
    tenths = math.floor(coverage * 1000 + 0.5)
    return f"被覆 {tenths // 10}.{tenths % 10}%"
