# 判断: 小数2桁に四捨五入し（.5 は切り上げ）、末尾の 0 は落とす。0.005 未満に丸まる値は 0.01 に引き上げ、「基準の 0 倍」と表示しない。bool と非数は TypeError、0 以下または有限でない値は ValueError とする。
import math

# 表示する最小の速度比を百分率の整数で表す（0.01 倍）
MIN_HUNDREDTHS = 1


# {"責務": "速度比の引数を型と範囲の両面から検査する（内部用）", "処理": "bool と非数を先に TypeError にし、次に有限でない値と 0 以下の値を ValueError にする", "引数": {"ratio": "検査する速度比"}, "戻り値": "なし（問題があれば例外を送出する）", "エラー": {"TypeError": "ratio が数値でない（bool を含む）", "ValueError": "ratio が 0 以下または有限でない"}}
def _check_ratio(ratio) -> None:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)):
        raise TypeError("ratio は数値で指定してください")
    # 無限大と NaN は表示できないので先に弾く
    if isinstance(ratio, float) and not math.isfinite(ratio):
        raise ValueError("ratio は有限な値である必要があります")
    if ratio <= 0:
        raise ValueError("ratio は 0 より大きい必要があります")


# {"責務": "速度比を百分率の整数に丸め、0.01 未満は 0.01 に引き上げる（内部用）", "処理": "100 倍して 0.5 を足した値を切り捨て、最小値 MIN_HUNDREDTHS 未満なら引き上げる", "引数": {"ratio": "0 より大きい有限な速度比"}, "戻り値": "百分率の整数（1 以上）", "エラー": {}}
def _round_hundredths(ratio: float) -> int:
    # .5 は切り上げる（組み込みの round は偶数丸めのため使わない）
    hundredths = math.floor(ratio * 100 + 0.5)
    # 0.01 未満に丸まった値は最小値にする
    return max(hundredths, MIN_HUNDREDTHS)


# {"責務": "速度比を「基準の X 倍」の表示文字列にする", "処理": "小数2桁に四捨五入し、小数部の末尾の 0 を落として「基準の X 倍」の形にする。最小は 0.01", "引数": {"ratio": "速度比。0 より大きい有限な数（int も可）"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "ratio が数値でない（bool を含む）", "ValueError": "ratio が 0 以下または有限でない"}}
def speed_ratio_text(ratio: float) -> str:
    # 引数の検査を先に行う
    _check_ratio(ratio)
    # 百分率の整数にしてから整数部と小数部に分ける
    whole, frac = divmod(_round_hundredths(ratio), 100)
    # 小数部は2桁で作り、末尾の 0 を落とす
    frac_text = f"{frac:02d}".rstrip("0")
    if frac_text:
        return f"基準の {whole}.{frac_text} 倍"
    # 小数部が 0 なら整数だけを表示する
    return f"基準の {whole} 倍"
