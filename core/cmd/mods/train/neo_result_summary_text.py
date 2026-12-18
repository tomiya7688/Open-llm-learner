# 判断: 損失と評価値は小数 4 桁に揃える。仕様の例「評価 0.567」は 3 桁だが、仕様の「小数 4 桁」を優先して「評価 0.5670」とする。損失は 0 以上、評価値は有限な値であること。型違い（bool を含む）は TypeError、範囲外や非有限な値は ValueError とする。
import math


# {"責務": "最終の損失と評価値を日本語の一行にする", "処理": "損失と評価値をそれぞれ小数 4 桁にし、「損失 0.1234 / 評価 0.5670」の形で返す", "引数": {"loss": "最終の損失。0 以上の有限な数", "score": "評価値。有限な数"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "loss または score が数値でない（bool を含む）", "ValueError": "loss が負、または loss と score のいずれかが有限でない"}}
def neo_result_summary_text(loss: float, score: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(loss, bool) or not isinstance(loss, (int, float)):
        raise TypeError("loss は数値で指定してください")
    if isinstance(score, bool) or not isinstance(score, (int, float)):
        raise TypeError("score は数値で指定してください")
    # 値の範囲を確認する
    if not math.isfinite(loss) or not math.isfinite(score):
        raise ValueError("loss と score は有限な値である必要があります")
    if loss < 0:
        raise ValueError("loss は 0 以上である必要があります")
    # 小数 4 桁で表示する
    return f"損失 {loss:.4f} / 評価 {score:.4f}"
