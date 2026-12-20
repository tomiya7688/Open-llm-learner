"""目標の実効バッチに届く勾配の積み上げ回数を求める純粋関数を提供するモジュール。

学習本体からは呼び出さず、単体で検査できる計算だけを持つ。
標準ライブラリのみに依存する。
"""


# plan_grad_accum
# {
#   "責務": "一度に載せられるバッチ（micro）から、目標の実効バッチに届く勾配の積み上げ回数を求める。",
#   "処理": "accum を ceil(target / micro) を整数演算で求め、effective を accum * micro とした tuple を返す。",
#   "引数": {
#     "micro_batch": "一度に載せられるバッチの大きさ（1 以上の int）。",
#     "target_batch": "目標の実効バッチの大きさ（1 以上の int）。"
#   },
#   "戻り値": "(accum, effective) の tuple。accum は積み上げ回数（int）、effective は実効バッチ（int）。",
#   "副作用": "なし。引数を変更しない。",
#   "エラー": "int でない（bool を含む）引数は TypeError。1 未満の引数は ValueError。",
#   "補足": "浮動小数点を使わず整数の切り上げで求めるため、大きな値でも誤差が出ない。effective は target 以上になる。"
# }
def plan_grad_accum(micro_batch: int, target_batch: int) -> tuple[int, int]:
    # 型の検査を先に行い、不正な値は計算に入れない。bool は int の部分型なので別に弾く。
    for name, value in (("micro_batch", micro_batch), ("target_batch", target_batch)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int である必要があります。")

    # 値の範囲を検査する。1 未満は積み上げの意味を持たない。
    for name, value in (("micro_batch", micro_batch), ("target_batch", target_batch)):
        if value < 1:
            raise ValueError(f"{name} は 1 以上である必要があります。")

    # 切り上げを整数演算で行い、割り切れない場合は 1 回分多く積み上げる。
    accum = -(-target_batch // micro_batch)
    # 実効バッチは積み上げ回数と micro の積で、target 以上になる。
    effective = accum * micro_batch
    return accum, effective
