# 判断: offload_mb は 0 以上、limit_mb は 1 以上の int に限る。使用量が上限と同じ時は 100% として通常表示し、上限を超えた時だけ「上限超過」にする。割合は .5 を切り上げた整数にする。bool は数値として扱わず TypeError にする。


# 退避の使用量の最小値（MB、0 を含む）
_MIN_USAGE_MB = 0
# 退避の上限の最小値（MB、0 は上限として扱えないため 1 から）
_MIN_LIMIT_MB = 1


# {"責務": "int の引数を型と最小値で検査する", "処理": "bool と int 以外は TypeError にする。最小値未満は ValueError にする", "引数": {"value": "検査する値", "name": "エラー文に出す引数名", "minimum": "許容する最小値"}, "戻り値": "なし", "エラー": {"TypeError": "int でない、または bool", "ValueError": "最小値未満"}}
def _check_int(value, name: str, minimum: int) -> None:
    # bool は int の一種だが、数値としては扱わないため先に弾く
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int で指定してください")
    # 範囲外は値の誤りとして ValueError にする
    if value < minimum:
        raise ValueError(f"{name} は {minimum} 以上で指定してください")


# {"責務": "分子と分母から、.5 を切り上げた整数の百分率を求める", "処理": "浮動小数点を使わず整数の演算で floor(n * 100 / d + 0.5) と同じ値を求める", "引数": {"numerator": "分子（0 以上の int）", "denominator": "分母（1 以上の int）"}, "戻り値": "百分率の整数", "エラー": {}}
def _percent_half_up(numerator: int, denominator: int) -> int:
    # 2 倍の分母で割ることで、.5 の位置を整数の範囲で切り上げる
    return (numerator * 200 + denominator) // (denominator * 2)


# {"責務": "退避の使用量と上限から、退避の状態を日本語の一行にする", "処理": "使用量が上限を超えた時は「上限超過（使用量 MB / 上限 MB）」を返す。それ以外は割合を .5 切り上げの整数にして「退避 N MB / 上限 M MB（P%）」を返す", "引数": {"offload_mb": "退避の使用量（MB）。0 以上の int", "limit_mb": "退避の上限（MB）。1 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "引数が int でない（bool を含む）", "ValueError": "offload_mb が負、または limit_mb が 0 以下"}}
def offload_budget_line(offload_mb: int, limit_mb: int) -> str:
    # 先に両方の引数を検査し、不正な値で表示を作らないようにする
    _check_int(offload_mb, "offload_mb", _MIN_USAGE_MB)
    _check_int(limit_mb, "limit_mb", _MIN_LIMIT_MB)
    # 上限を超えた時は超過として表示し、割合は出さない
    if offload_mb > limit_mb:
        return f"上限超過（{offload_mb} MB / {limit_mb} MB）"
    # 割合は .5 を切り上げた整数にする
    percent = _percent_half_up(offload_mb, limit_mb)
    # 使用量と上限は単位の MB を付けて、同じ書式で並べる
    return f"退避 {offload_mb} MB / 上限 {limit_mb} MB（{percent}%）"
