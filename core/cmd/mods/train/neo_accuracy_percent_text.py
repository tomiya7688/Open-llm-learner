# 判断: 未指定や数値以外は TypeError（bool も TypeError）。0.0 未満・1.0 超・NaN は ValueError とする。int の 0 と 1 は 0.0 と 1.0 として扱う。
import math


# {"責務": "正解率の型を検査して float に変換する", "処理": "bool と数値以外を TypeError で弾き、int と float は float にして返す", "引数": {"value": "検査する値"}, "戻り値": "float に変換した値", "エラー": {"TypeError": "value が int/float 以外、または bool"}}
def _as_float_rate(value) -> float:
    # bool は int のサブクラスなので、数値判定より前に明示的に弾く
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError("正解率は数値で指定してください")
    # 以降の範囲判定を float で一様に行うため変換する
    return float(value)


# {"責務": "正解率が 0.0〜1.0 の範囲にあるか検査する", "処理": "NaN と範囲外を ValueError で弾く", "引数": {"value": "float に変換済みの正解率"}, "戻り値": "なし（問題があれば例外）", "エラー": {"ValueError": "NaN、0.0 未満、1.0 を超える値"}}
def _check_rate_range(value: float) -> None:
    # NaN は比較が全て偽になるため、範囲判定より前に確認する
    if math.isnan(value):
        raise ValueError("正解率は NaN にできません")
    # 正解率は割合なので 0.0 以上 1.0 以下で定義される。無限大もこの判定で弾かれる
    if value < 0.0 or value > 1.0:
        raise ValueError("正解率は 0.0 以上 1.0 以下である必要があります")


# {"責務": "正解率を百分率の表示行にする", "処理": "型と範囲を検査し、100 倍して小数1桁の「正解率 87.5%」を作る", "引数": {"rate": "正解率。0.0 以上 1.0 以下の有限な数（int の 0 と 1 も可、bool は不可）"}, "戻り値": "「正解率 X.X%」の形の文字列", "エラー": {"TypeError": "rate が int/float 以外、または bool", "ValueError": "rate が NaN、0.0 未満、または 1.0 を超える"}}
def neo_accuracy_percent_text(rate: float) -> str:
    # 型を先に、範囲を後に検査し、不正な値を計算に使わない
    value = _as_float_rate(rate)
    _check_rate_range(value)
    # 割合を百分率に直す。0.875 のような値は 87.5 になる
    percent = value * 100.0
    # 表示は小数1桁に固定する。百分率は1桁で十分な精度を示せ、桁のずれも防げる
    return f"正解率 {percent:.1f}%"
