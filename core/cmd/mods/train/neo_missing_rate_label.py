# 判断: 境界値は仕様どおり 0.05 と 0.3 を含む側（以下）に入れる。範囲外（0 未満・1 超・有限でない値）は ValueError、型違い（bool を含む）は TypeError とする。
import math


# {"責務": "欠けている割合を日本語の段階ラベルにする", "処理": "rate が 0.05 以下なら「ほぼ欠けなし」、0.3 以下なら「一部欠けあり」、それより大きければ「欠けが多い」を返す", "引数": {"rate": "欠けている割合。0 以上 1 以下の数"}, "戻り値": "段階ラベルの文字列", "エラー": {"TypeError": "rate が数値でない、または bool である", "ValueError": "rate が有限でない、または 0 未満か 1 を超える"}}
def neo_missing_rate_label(rate: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(rate, bool) or not isinstance(rate, (int, float)):
        raise TypeError("rate は数値で指定してください")
    # 値の範囲を確認する
    if isinstance(rate, float) and not math.isfinite(rate):
        raise ValueError("rate は有限な値である必要があります")
    if rate < 0 or rate > 1:
        raise ValueError("rate は 0 以上 1 以下である必要があります")
    # 境界値は以下の側に含める
    if rate <= 0.05:
        return "ほぼ欠けなし"
    if rate <= 0.3:
        return "一部欠けあり"
    return "欠けが多い"
