# 判断: 再試行の待ち時間は min(cap, base × 2^attempt) とし、2^attempt が桁あふれする巨大な attempt は cap を返す。base と cap が同じ値の場合は cap を返す。
"""再試行の待ち時間を指数的に増やし、上限で頭打ちにするモジュール。外部接続・ファイル書き込み・GUI は行わない。"""

import math


def _is_real_number(value) -> bool:
    # bool は数値とみなさない。int と float のみを数値として扱う
    return isinstance(value, (int, float)) and not isinstance(value, bool)


# {"責務": "再試行の待ち時間を指数的に計算し上限で頭打ちにする", "処理": "引数を検査し、base × 2^attempt と cap の小さい方を float で返す", "引数": "attempt: 0 以上の int の試行番号、base: 0 より大きい有限の数の初期待ち時間、cap: base 以上で 0 より大きい有限の数の上限", "戻り値": "待ち時間の float", "エラー": "型違いは TypeError、attempt が負・base や cap が有限でない・0 以下・cap が base より小さい場合は ValueError", "補足": "attempt が非常に大きく桁あふれする場合は cap を返す"}
def retry_delay(attempt: int, base: float, cap: float) -> float:
    # attempt は bool を除く int のみ受け付ける
    if not isinstance(attempt, int) or isinstance(attempt, bool):
        raise TypeError("attempt は int で指定してください")
    if not _is_real_number(base) or not _is_real_number(cap):
        raise TypeError("base と cap は数値で指定してください")

    # 値の範囲を検査する
    if attempt < 0:
        raise ValueError("attempt は 0 以上で指定してください")
    if not (math.isfinite(base) and math.isfinite(cap)):
        raise ValueError("base と cap は有限の値で指定してください")
    if base <= 0 or cap <= 0:
        raise ValueError("base と cap は 0 より大きく指定してください")
    if cap < base:
        raise ValueError("cap は base 以上で指定してください")

    # 2^attempt が大きすぎて float に収まらない場合は上限の cap を結果にする
    try:
        raw = float(base) * (2.0 ** attempt)
    except OverflowError:
        return float(cap)
    return float(min(float(cap), raw))
