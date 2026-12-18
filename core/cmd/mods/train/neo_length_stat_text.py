# 判断: 小数 1 桁は四捨五入（.5 を切り上げ）にする。浮動小数の表示誤差を避けるため、10 倍して整数にしてから桁を分ける。負または有限でない値は ValueError、型違い（bool を含む）は TypeError とする。
import math


# {"責務": "文字数の平均を「平均 N.N 文字」の日本語一行にする", "処理": "mean_chars を小数 1 桁で四捨五入し、整数部と小数部に分けて「平均 N.N 文字」の形で返す", "引数": {"mean_chars": "文字数の平均。0 以上の有限な数"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "mean_chars が数値でない、または bool である", "ValueError": "mean_chars が負または有限でない"}}
def neo_length_stat_text(mean_chars: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(mean_chars, bool) or not isinstance(mean_chars, (int, float)):
        raise TypeError("mean_chars は数値で指定してください")
    # 値の範囲を確認する
    if isinstance(mean_chars, float) and not math.isfinite(mean_chars):
        raise ValueError("mean_chars は有限な値である必要があります")
    if mean_chars < 0:
        raise ValueError("mean_chars は 0 以上である必要があります")
    # 10 倍して .5 を切り上げ、整数の十分の一単位にする
    tenths = math.floor(mean_chars * 10 + 0.5)
    return f"平均 {tenths // 10}.{tenths % 10} 文字"
