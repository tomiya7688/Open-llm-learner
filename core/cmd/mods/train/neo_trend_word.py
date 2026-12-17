# 判断: 未指定や数値以外は TypeError（bool も TypeError）。負・NaN・無限大は ValueError とする。差の絶対値が 0.001 未満なら「横ばい」、0.001 ちょうどは変化ありとして向きで判定する。
import math

# 差の絶対値がこの値未満なら「横ばい」とみなす。学習中の小さな揺れを改善や悪化と誤認しないための閾値
_FLAT_THRESHOLD = 0.001


# {"責務": "損失の型を検査して float に変換する", "処理": "bool と数値以外を TypeError で弾き、int と float は float にして返す", "引数": {"value": "検査する値", "name": "エラーメッセージに出す引数名"}, "戻り値": "float に変換した値", "エラー": {"TypeError": "value が int/float 以外、または bool"}}
def _as_float_loss(value, name: str) -> float:
    # bool は int のサブクラスなので、数値判定より前に明示的に弾く
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} は数値で指定してください")
    # 以降の比較を float で一様に行うため変換する
    return float(value)


# {"責務": "損失が意味を持つ範囲にあるか検査する", "処理": "NaN・無限大・負の値を ValueError で弾く", "引数": {"name": "エラーメッセージに出す引数名", "value": "float に変換済みの損失"}, "戻り値": "なし（問題があれば例外）", "エラー": {"ValueError": "NaN、無限大、0 未満の値"}}
def _check_loss_range(name: str, value: float) -> None:
    # NaN は比較が全て偽になり、差の判定がすり抜けるため最初に確認する
    if math.isnan(value):
        raise ValueError(f"{name} は NaN にできません")
    # 無限大との差は意味を持たないので、有限な値だけを通す
    if math.isinf(value):
        raise ValueError(f"{name} は有限な値である必要があります")
    # 損失は 0 以上。負の値は入力の誤りとして扱う
    if value < 0:
        raise ValueError(f"{name} は 0 以上である必要があります")


# {"責務": "直前と今回の損失から傾向の語を返す", "処理": "両方を検査し、差が閾値未満なら「横ばい」、今回が小さければ「改善」、大きければ「悪化」を返す", "引数": {"prev_loss": "直前の損失。0 以上の有限な数", "loss": "今回の損失。0 以上の有限な数"}, "戻り値": "「横ばい」「改善」「悪化」のいずれか", "エラー": {"TypeError": "どちらかが int/float 以外、または bool", "ValueError": "どちらかが負、NaN、無限大"}}
def neo_trend_word(prev_loss: float, loss: float) -> str:
    # 両方の型を先に、範囲を後に検査してから比較する
    prev = _as_float_loss(prev_loss, "prev_loss")
    current = _as_float_loss(loss, "loss")
    _check_loss_range("prev_loss", prev)
    _check_loss_range("loss", current)
    # 差の大きさを先に見て横ばいを判定する。向きより先に見るのは、微小な揺れを改善・悪化にしないため
    if abs(current - prev) < _FLAT_THRESHOLD:
        return "横ばい"
    # 損失は小さいほど良いので、今回が直前より小さければ改善
    if current < prev:
        return "改善"
    # それ以外（今回が大きい）は悪化
    return "悪化"
