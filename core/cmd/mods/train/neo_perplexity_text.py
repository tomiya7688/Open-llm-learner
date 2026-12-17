# 判断: 未指定や数値以外は TypeError（bool も TypeError）。負・NaN・無限大・50 を超える値は ValueError とする。ちょうど 50 は許容する。
import math

# 損失の上限。exp(50) は約 5.2e21 で、表示の桁が大きくなりすぎない最大の値として選んだ
_MAX_LOSS = 50.0


# {"責務": "損失の型を検査して float に変換する", "処理": "bool と数値以外を TypeError で弾き、int と float は float にして返す", "引数": {"value": "検査する値"}, "戻り値": "float に変換した値", "エラー": {"TypeError": "value が int/float 以外、または bool"}}
def _as_float_loss(value) -> float:
    # bool は int のサブクラスなので、数値判定より前に明示的に弾く
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("loss は数値で指定してください")
    # 以降の範囲判定を float で一様に行うため変換する
    return float(value)


# {"責務": "損失が計算できる範囲にあるか検査する", "処理": "NaN・無限大・負・上限超えを ValueError で弾く", "引数": {"value": "float に変換済みの損失"}, "戻り値": "なし（問題があれば例外）", "エラー": {"ValueError": "NaN、無限大、0 未満、50 を超える値"}}
def _check_loss_range(value: float) -> None:
    # NaN は比較が全て偽になるため、範囲判定より前に確認する
    if math.isnan(value):
        raise ValueError("loss は NaN にできません")
    # 無限大は exp の結果も無限大になり表示できないので弾く
    if math.isinf(value):
        raise ValueError("loss は有限な値である必要があります")
    # 損失は 0 以上。負の値は入力の誤りとして扱う
    if value < 0:
        raise ValueError("loss は 0 以上である必要があります")
    # 50 を超えると exp の結果が巨大になり表示の意味を失うため、上限で止める（オーバーフロー回避）
    if value > _MAX_LOSS:
        raise ValueError("loss は 50 以下である必要があります")


# {"責務": "損失からパープレキシティを求め表示行にする", "処理": "値を検査して exp(損失) を計算し、小数2桁の「パープレキシティ 3.42」を作る", "引数": {"loss": "損失。0 以上 50 以下の有限な数（int も可、bool は不可）"}, "戻り値": "「パープレキシティ X.XX」の形の文字列", "エラー": {"TypeError": "loss が int/float 以外、または bool", "ValueError": "loss が負、NaN、無限大、または 50 を超える"}}
def neo_perplexity_text(loss: float) -> str:
    # 型と範囲を先に検査し、不正な値で exp を計算しない
    value = _as_float_loss(loss)
    _check_loss_range(value)
    # パープレキシティは損失の指数。交差エントロピー損失を exp で戻すのが定義
    perplexity = math.exp(value)
    # 表示は小数2桁に固定する。値が大きいほど桁が増えるため、2桁に揃えて比べやすくする
    return f"パープレキシティ {perplexity:.2f}"
