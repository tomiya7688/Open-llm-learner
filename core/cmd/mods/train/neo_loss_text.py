# 判断: 未指定（None）や文字列など数値以外は TypeError。bool も TypeError（True を 1.0 として扱わない）。負・NaN・無限大は損失として意味を持たないため ValueError とする。
import math


# {"責務": "損失の型を検査して float に変換する", "処理": "bool と数値以外を TypeError で弾き、int と float は float にして返す", "引数": {"value": "検査する値"}, "戻り値": "float に変換した値", "エラー": {"TypeError": "value が int/float 以外、または bool"}}
def _as_float_loss(value) -> float:
    # bool は int のサブクラスなので、数値判定より前に明示的に弾く
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("loss は数値で指定してください")
    # 以降の範囲判定を float で一様に行うため変換する
    return float(value)


# {"責務": "損失の値が意味を持つ範囲にあるか検査する", "処理": "NaN・無限大・負の値を ValueError で弾く", "引数": {"value": "float に変換済みの損失"}, "戻り値": "なし（問題があれば例外）", "エラー": {"ValueError": "NaN、無限大、0 未満の値"}}
def _check_loss_range(value: float) -> None:
    # NaN は比較が全て偽になり「負でない」と誤判定されるため、最初に確認する
    if math.isnan(value):
        raise ValueError("loss は NaN にできません")
    # 無限大は損失として意味がないので、有限な値だけを通す
    if math.isinf(value):
        raise ValueError("loss は有限な値である必要があります")
    # 損失は誤差の大きさを表すので、負の値は入力の誤りとして扱う
    if value < 0:
        raise ValueError("loss は 0 以上である必要があります")


# {"責務": "学習の損失を小数4桁の表示行にする", "処理": "型と値の範囲を検査し、-0.0 を 0.0 に揃えてから小数4桁の「損失 0.1234」を作る", "引数": {"loss": "損失。0 以上の有限な数（int も可、bool は不可）"}, "戻り値": "「損失 X.XXXX」の形の文字列", "エラー": {"TypeError": "loss が int/float 以外、または bool", "ValueError": "loss が負、NaN、無限大"}}
def neo_loss_text(loss: float) -> str:
    # 型を先に、範囲を後に検査し、不正な値を書式化の段階へ渡さない
    value = _as_float_loss(loss)
    _check_loss_range(value)
    # -0.0 は 0 と同じ意味だが、書式にすると "-0.0000" になるため 0.0 に揃える
    value = value + 0.0
    # 表示は小数4桁に固定する。桁数を固定すると、損失の推移を並べた時に桁がずれない
    # 小数の丸めは Python の書式指定に任せる（二進数の誤差はこの桁数では表示に影響しない）
    return f"損失 {value:.4f}"
