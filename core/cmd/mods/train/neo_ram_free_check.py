# 判断: 空き RAM が必要量以上なら「ok」、不足なら「メモリ不足」を返す。比較は以上で行い、同じ値は ok とする。
import math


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


# {"責務": "空き RAM と必要量を比べ、判定結果の文字列を返す", "処理": "free_gb が need_gb 以上なら「ok」、未満なら「メモリ不足」を返す", "引数": {"free_gb": "空き RAM（GB）。0 以上の有限な数", "need_gb": "必要量（GB）。0 以上の有限な数"}, "戻り値": "「ok」または「メモリ不足」", "エラー": {"TypeError": "数値でない、または bool を含む", "ValueError": "負または有限でない値"}}
def neo_ram_free_check(free_gb: float, need_gb: float) -> str:
    # 両方の引数を先に確認する
    _require_number("free_gb", free_gb)
    _require_number("need_gb", need_gb)
    # 空きが必要量以上なら ok にする
    if free_gb >= need_gb:
        return "ok"
    return "メモリ不足"
