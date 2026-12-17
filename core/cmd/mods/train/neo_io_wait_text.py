# 判断: I/O 待ち割合は 0 以上 1 以下の数値のみ受け付け、整数パーセントは小数第1位での四捨五入（.5 は切り上げ）にする。
import math


# {"責務": "I/O 待ち割合を整数パーセントの一行の日本語にする", "処理": "割合が 0 以上 1 以下であることを確かめ、百分率に直して四捨五入し「I/O 待ち 12%」の形にする", "引数": {"ratio": "I/O 待ち割合（float または int）。0 以上 1 以下"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "ratio が数値でない（bool を含む）", "ValueError": "ratio が範囲外、または有限でない"}}
def io_wait_text(ratio: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)):
        raise TypeError("ratio は数値で指定してください")
    # 値の範囲を確認する
    if not math.isfinite(float(ratio)):
        raise ValueError("ratio は有限な値である必要があります")
    if ratio < 0 or ratio > 1:
        raise ValueError("ratio は 0 以上 1 以下である必要があります")
    # .5 は切り上げの四捨五入にする（組み込みの round は偶数丸めのため使わない）
    percent = math.floor(float(ratio) * 100 + 0.5)
    return f"I/O 待ち {percent}%"
