# 判断: 割合は 0 以上 1 以下の数だけを受け付け、塗りのマス数は四捨五入（.5 は切り上げ）で決める。bool は数値として扱わず TypeError とする。
import math


BAR_LENGTH = 10  # 棒の全長（マス数）
FILLED_CHAR = "█"  # 塗りのマス
EMPTY_CHAR = "░"  # 空きのマス


# {"責務": "容量の割合を長さ10の棒の文字列にする", "処理": "割合に10を掛けて四捨五入した数だけ塗りを並べ、残りを空きで埋める", "引数": {"ratio": "容量の割合。0 以上 1 以下の int または有限な float"}, "戻り値": "長さ10の棒の文字列。例えば 0.5 は █████░░░░░ になる", "エラー": {"TypeError": "ratio が数値でない、または bool", "ValueError": "ratio が 0 未満、1 より大きい、または有限でない"}}
def size_bar_text(ratio: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)):
        raise TypeError("ratio は数値で指定してください")
    # 有限性と範囲を確認する
    if isinstance(ratio, float) and not math.isfinite(ratio):
        raise ValueError("ratio は有限な値である必要があります")
    if ratio < 0 or ratio > 1:
        raise ValueError("ratio は 0 以上 1 以下である必要があります")
    # .5 は切り上げて塗りのマス数を決める（組み込みの round は偶数丸めのため使わない）
    filled = math.floor(ratio * BAR_LENGTH + 0.5)
    return FILLED_CHAR * filled + EMPTY_CHAR * (BAR_LENGTH - filled)
