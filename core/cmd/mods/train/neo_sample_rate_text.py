# 判断: 毎秒のサンプル数は小数第1位に丸めて表示する。負または有限でない値は ValueError、型違い（bool を含む）は TypeError とする。
import math


# {"責務": "毎秒のサンプル数を日本語の表示文字列にする", "処理": "型と範囲を確かめ、小数第1位の数値に「サンプル/秒」を付けて返す", "引数": {"rate": "毎秒のサンプル数（0 以上の有限な int または float）"}, "戻り値": "例『12.5 サンプル/秒』の形の表示文字列", "副作用": "なし", "エラー": {"TypeError": "rate が数値でない（bool を含む）", "ValueError": "rate が負、または有限でない（NaN・無限大）"}}
def sample_rate_line(rate: float) -> str:
    # 型を先に確かめる（bool は数値として扱わない）
    if isinstance(rate, bool) or not isinstance(rate, (int, float)):
        raise TypeError("rate は数値で指定してください")
    # 値の範囲を確かめる
    if not math.isfinite(rate):
        raise ValueError("rate は有限な値である必要があります")
    if rate < 0:
        raise ValueError("rate は 0 以上である必要があります")
    # 小数第1位に整えて単位を付ける
    return f"{rate:.1f} サンプル/秒"
