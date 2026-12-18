# 判断: 損失の区分は 1.0 未満を「低い」、3.0 未満を「中くらい」、それ以上を「高い」とする。損失は 0 以上の有限な数であること。型違い（bool を含む）は TypeError、負や非有限な値は ValueError とする。
import math


# {"責務": "損失の大きさを日本語の区分ラベルにする", "処理": "損失が 1.0 未満なら「低い」、3.0 未満なら「中くらい」、それ以上なら「高い」を返す", "引数": {"loss": "損失。0 以上の有限な数"}, "戻り値": "「低い」「中くらい」「高い」のいずれか", "エラー": {"TypeError": "loss が数値でない（bool を含む）", "ValueError": "loss が負、または有限でない"}}
def neo_loss_bucket_label(loss: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(loss, bool) or not isinstance(loss, (int, float)):
        raise TypeError("loss は数値で指定してください")
    # 値の範囲を確認する
    if not math.isfinite(loss):
        raise ValueError("loss は有限な値である必要があります")
    if loss < 0:
        raise ValueError("loss は 0 以上である必要があります")
    # 境界は仕様どおり、1.0 と 3.0 は上の区分に入る
    if loss < 1.0:
        return "低い"
    if loss < 3.0:
        return "中くらい"
    return "高い"
