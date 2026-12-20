"""適応計算量の停止判定を行う純粋関数を提供するモジュール。

画面・学習本体からは呼び出さず、単体で検査できる判定だけを持つ。
標準ライブラリのみに依存する。
"""

import math


# should_halt
# {
#   "責務": "反復ごとの変化量の履歴から、適応計算量の反復を止めてよいかを判定する。",
#   "処理": "反復回数が min_steps 以上で、末尾の変化量が threshold 未満なら停止、それ以外は継続とする。deltas が空なら継続とする。",
#   "引数": {
#     "deltas": "各反復での変化量の列（0 以上の有限な float）。",
#     "threshold": "停止とみなす変化量の上限（0 より大きく有限な float）。",
#     "min_steps": "停止判定を始める最小の反復回数（1 以上の int）。"
#   },
#   "戻り値": {
#     "halt": "停止するなら True、継続するなら False。",
#     "steps": "deltas の長さ（反復回数）。",
#     "last_delta": "deltas の末尾の値。deltas が空なら None。"
#   },
#   "副作用": "なし。引数を変更しない。",
#   "エラー": "threshold が 0 以下・有限でない、min_steps が int でない・1 未満、deltas に負数・NaN・無限大が含まれる場合は ValueError。",
#   "補足": "bool は int の部分型だが min_steps では不正として扱う。"
# }
def should_halt(deltas: list[float], threshold: float, min_steps: int) -> dict:
    # 引数の検証を先に行い、不正な値は計算に入れない。
    if isinstance(min_steps, bool) or not isinstance(min_steps, int):
        raise ValueError("min_steps は int で指定してください")
    if min_steps < 1:
        raise ValueError("min_steps は 1 以上で指定してください")
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)):
        raise ValueError("threshold は有限な正の数で指定してください")
    if not math.isfinite(threshold) or threshold <= 0:
        raise ValueError("threshold は有限な正の数で指定してください")

    # 変化量は 0 以上の有限な数だけを受け付ける。
    for value in deltas:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("deltas の要素は数値で指定してください")
        if math.isnan(value) or math.isinf(value):
            raise ValueError("deltas に NaN や無限大は含められません")
        if value < 0:
            raise ValueError("deltas に負数は含められません")

    steps = len(deltas)
    if steps == 0:
        # 反復が無いので停止しない。
        return {"halt": False, "steps": 0, "last_delta": None}

    last_delta = float(deltas[-1])
    # 最小反復数に達し、末尾の変化量が閾値未満なら停止する。
    halt = steps >= min_steps and last_delta < threshold
    return {"halt": halt, "steps": steps, "last_delta": last_delta}
