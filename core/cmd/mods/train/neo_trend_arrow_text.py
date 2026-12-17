# 判断: 傾きが 0 ちょうどの時だけ横ばいとし、わずかな正負も上昇・下降として扱う。非有限値は ValueError、型違い（bool を含む）は TypeError とする。
import math


# {"責務": "損失の傾きを向きを示す矢印の文字にする", "処理": "slope の符号で ↑（正）、↓（負）、→（0）のいずれかを選ぶ", "引数": {"slope": "傾き（float。有限）。正なら上昇、負なら下降、0 なら横ばい"}, "戻り値": "「↑」「↓」「→」のいずれか", "エラー": {"TypeError": "slope が数値でない（bool を含む）", "ValueError": "slope が有限でない"}}
def trend_arrow_text(slope: float) -> str:
    # 型と有限性を先に確認する（bool は数値として扱わない）
    if isinstance(slope, bool) or not isinstance(slope, (int, float)):
        raise TypeError("slope は数値で指定してください")
    if not math.isfinite(slope):
        raise ValueError("slope は有限な値である必要があります")
    # 符号で矢印を決める
    if slope > 0:
        return "↑"
    if slope < 0:
        return "↓"
    return "→"
