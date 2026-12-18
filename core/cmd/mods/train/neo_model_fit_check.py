# 判断: 純粋関数。副作用なし。
import math


# {"責務": "モデルの必要メモリが利用可能メモリに収まるかを判定する", "処理": "model_gb が avail_gb 以下なら ok、超えたら problems に「モデルが載らない」を入れる", "引数": {"model_gb": "モデルの必要メモリ（GB）。0 以上の有限な数", "avail_gb": "利用可能メモリ（GB）。0 以上の有限な数"}, "戻り値": "ok と problems を持つ辞書。problems は list", "エラー": {"TypeError": "数値でない（bool を含む）", "ValueError": "負または有限でない"}}
def neo_model_fit_check(model_gb: float, avail_gb: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(model_gb, bool) or not isinstance(model_gb, (int, float)):
        raise TypeError("model_gb は数値で指定してください")
    if isinstance(avail_gb, bool) or not isinstance(avail_gb, (int, float)):
        raise TypeError("avail_gb は数値で指定してください")
    # 値の範囲を確認する
    if not math.isfinite(model_gb) or model_gb < 0:
        raise ValueError("model_gb は 0 以上の有限な値である必要があります")
    if not math.isfinite(avail_gb) or avail_gb < 0:
        raise ValueError("avail_gb は 0 以上の有限な値である必要があります")
    # 必要メモリが利用可能メモリを超えたら載らないと判定する
    if model_gb <= avail_gb:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["モデルが載らない"]}
