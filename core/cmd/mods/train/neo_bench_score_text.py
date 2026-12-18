# 判断: ベンチマーク点は 0 と 1 を含む範囲だけを受け付け、小数 3 桁で表す。範囲外と有限でない値は ValueError にする。
import math


# {"責務": "ベンチマーク点を表示用の一行にする", "処理": "型と範囲を検査し、点を小数 3 桁にして「スコア 0.123」の形で返す", "引数": {"score": "ベンチマーク点（0 以上 1 以下の有限な数）"}, "戻り値": "「スコア 0.123」の形の文字列", "エラー": {"TypeError": "score が数値でない（bool を含む）", "ValueError": "score が 0 未満または 1 より大きい、または有限でない"}}
def neo_bench_score_text(score: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(score, bool) or not isinstance(score, (int, float)):
        raise TypeError("score は数値で指定してください")
    # 値が有限で 0 以上 1 以下であることを確認する
    if not math.isfinite(score):
        raise ValueError("score は有限な値である必要があります")
    if score < 0 or score > 1:
        raise ValueError("score は 0 以上 1 以下である必要があります")
    # 小数 3 桁にして表示する
    return f"スコア {score:.3f}"
