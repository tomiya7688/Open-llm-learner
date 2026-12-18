# 判断: モデル容量が VRAM の 0.9 倍以下なら「ok」、超えるなら「VRAM に収まらない」を返す。0.9 倍は作業用の余裕として固定する。負の値は ValueError にする。
import math


# VRAM の使用可能割合（余裕として 0.9 倍を上限にする）
_USABLE_RATIO = 0.9


# {"責務": "非数値・bool・負・有限でない値を拒否する内部確認を行う", "処理": "型を先に確認し、次に有限性と負でないことを確認する", "引数": {"name": "エラー文に出す引数名", "value": "確認する値"}, "戻り値": "なし（問題があれば例外を送出する）", "エラー": {"TypeError": "数値でない、または bool を含む", "ValueError": "有限でない、または負の値"}}
def _require_number(name: str, value) -> None:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} は数値で指定してください")
    # 有限でない値は比較の結果が定まらないため拒否する
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError(f"{name} は有限な値である必要があります")
    # 容量は負にできない
    if value < 0:
        raise ValueError(f"{name} は 0 以上である必要があります")


# {"責務": "モデル容量が VRAM に収まるかを判定する", "処理": "model_gb が vram_gb の 0.9 倍以下なら「ok」、超えるなら「VRAM に収まらない」を返す", "引数": {"model_gb": "モデル容量（GB）。0 以上の有限な数", "vram_gb": "VRAM 容量（GB）。0 以上の有限な数"}, "戻り値": "「ok」または「VRAM に収まらない」", "エラー": {"TypeError": "数値でない、または bool を含む", "ValueError": "負または有限でない値"}}
def neo_vram_fit_check(model_gb: float, vram_gb: float) -> str:
    # 両方の引数を先に確認する
    _require_number("model_gb", model_gb)
    _require_number("vram_gb", vram_gb)
    # 使用可能な容量（VRAM の 0.9 倍）に収まるかを見る
    if model_gb <= vram_gb * _USABLE_RATIO:
        return "ok"
    return "VRAM に収まらない"
