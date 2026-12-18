# 判断: 純粋関数。副作用なし。
import math


# {"責務": "モデルが利用可能メモリに載らない時に退避が必要かを判定する", "処理": "model_gb が avail_gb 以下なら ok。超える時、退避先が none なら problems に「退避が必要」を入れ、cpu・disk なら ok とする", "引数": {"model_gb": "モデルの必要メモリ（GB）。0 以上の有限な数", "avail_gb": "利用可能メモリ（GB）。0 以上の有限な数", "offload": "退避先。none・cpu・disk のいずれかの str"}, "戻り値": "ok と problems を持つ辞書。problems は list", "エラー": {"TypeError": "数値でない（bool を含む）、または offload が str でない", "ValueError": "数値が負または有限でない、または offload が none・cpu・disk 以外"}}
def neo_offload_plan_check(model_gb: float, avail_gb: float, offload: str) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(model_gb, bool) or not isinstance(model_gb, (int, float)):
        raise TypeError("model_gb は数値で指定してください")
    if isinstance(avail_gb, bool) or not isinstance(avail_gb, (int, float)):
        raise TypeError("avail_gb は数値で指定してください")
    if not isinstance(offload, str):
        raise TypeError("offload は str で指定してください")
    # 値の範囲を確認する
    if not math.isfinite(model_gb) or model_gb < 0:
        raise ValueError("model_gb は 0 以上の有限な値である必要があります")
    if not math.isfinite(avail_gb) or avail_gb < 0:
        raise ValueError("avail_gb は 0 以上の有限な値である必要があります")
    if offload not in ("none", "cpu", "disk"):
        raise ValueError("offload は none・cpu・disk のいずれかである必要があります")
    # 載るなら退避は不要
    if model_gb <= avail_gb:
        return {"ok": True, "problems": []}
    # 退避先が none で載らない場合は退避が必要になる
    if offload == "none":
        return {"ok": False, "problems": ["退避が必要"]}
    # 退避先があれば ok とする
    return {"ok": True, "problems": []}
