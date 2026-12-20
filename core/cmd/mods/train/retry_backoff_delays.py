"""再試行の待ち時間（指数バックオフ）を作る純粋関数を提供する。"""

import math


# {"責務": "配布元からの取得が失敗したときの、指数的に延びる再試行の待ち時間一覧を作る", "処理": "1 回目の待ち時間を base_seconds とし、以降は 2 倍ずつ延ばして cap_seconds で頭打ちにする。待ち時間は attempts - 1 個", "引数": "attempts: int（1 以上）、base_seconds: float（0 より大きく有限）、cap_seconds: float（base_seconds 以上で有限）", "戻り値": "list[float]。長さは attempts - 1。i 番目（0 始まり）は min(base * 2**i, cap)", "エラー": "bool を含む型違いは TypeError。範囲外（attempts < 1、base が 0 以下または非有限、cap < base または非有限）は ValueError", "補足": "純粋関数。引数を変更せず、外部状態も使わない。2 倍は反復で行い、大きな指数でも OverflowError にならない"}
def build_backoff_delays(attempts, base_seconds, cap_seconds):
    # 整数の引数を検査する（bool は int の下位型なので明示的に除外する）
    if isinstance(attempts, bool) or not isinstance(attempts, int):
        raise TypeError("attempts は int で指定してください")
    if attempts < 1:
        raise ValueError("attempts は 1 以上で指定してください")

    # 実数の引数を検査する（bool は除外し、int と float を受け付ける）
    for name, value in (("base_seconds", base_seconds), ("cap_seconds", cap_seconds)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} は数値で指定してください")

    base = float(base_seconds)
    cap = float(cap_seconds)

    # 有限かつ範囲内かを確かめる
    if not math.isfinite(base) or base <= 0.0:
        raise ValueError("base_seconds は 0 より大きく有限な値で指定してください")
    if not math.isfinite(cap) or cap < base:
        raise ValueError("cap_seconds は base_seconds 以上の有限な値で指定してください")

    # 待ち時間を作る。2 倍を反復で行い、指数の大きさによる溢れを避ける
    delays = []
    current = base
    for _ in range(attempts - 1):
        delays.append(min(current, cap))
        current = current * 2.0
    return delays
