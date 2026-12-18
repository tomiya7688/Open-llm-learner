# 判断: 比率の境界（0.5 倍・0.9 倍）ちょうどは手前の区分に入れる。比率は除算を使わず、整数倍の掛け算で比べて誤差を避ける。モデル容量は 0 以上、RAM は 0 より大きい有限な数とし、範囲外は ValueError、型違い（bool を含む）は TypeError とする。
import math


# {"責務": "モデル容量と RAM の比からモデルの収まり具合を日本語の一語で返す", "処理": "model_gb が ram_gb の 0.5 倍以下なら「快適」、0.9 倍以下なら「ぎりぎり」、超えたら「不足」を返す", "引数": {"model_gb": "モデル容量（GB）。0 以上の有限な数", "ram_gb": "RAM（GB）。0 より大きい有限な数"}, "戻り値": "「快適」「ぎりぎり」「不足」のいずれか", "エラー": {"TypeError": "model_gb または ram_gb が数値でない、または bool である", "ValueError": "model_gb が負または有限でない、または ram_gb が 0 以下または有限でない"}}
def neo_model_fit_label(model_gb: float, ram_gb: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(model_gb, bool) or not isinstance(model_gb, (int, float)):
        raise TypeError("model_gb は数値で指定してください")
    if isinstance(ram_gb, bool) or not isinstance(ram_gb, (int, float)):
        raise TypeError("ram_gb は数値で指定してください")
    # 値の範囲を確認する
    if isinstance(model_gb, float) and not math.isfinite(model_gb):
        raise ValueError("model_gb は有限な値である必要があります")
    if model_gb < 0:
        raise ValueError("model_gb は 0 以上である必要があります")
    if isinstance(ram_gb, float) and not math.isfinite(ram_gb):
        raise ValueError("ram_gb は有限な値である必要があります")
    if ram_gb <= 0:
        raise ValueError("ram_gb は 0 より大きい必要があります")
    # 0.5 倍以下は快適、0.9 倍以下はぎりぎり、それを超えると不足とする
    if model_gb * 2 <= ram_gb:
        return "快適"
    if model_gb * 10 <= ram_gb * 9:
        return "ぎりぎり"
    return "不足"
