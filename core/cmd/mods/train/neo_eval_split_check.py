# 判断: 未指定（None）と文字列は TypeError とする。bool は数値として扱わない。範囲外や NaN・無限大は problems に入れて返し、その時 percent は空文字にする。
from decimal import Decimal, ROUND_HALF_UP
import math


# {"責務": "検証データの割合が 1%〜50% の範囲にあるかを検査し、表示用の百分率を作る", "処理": "数値型を確認し、有限かつ 0.01 以上 0.5 以下かを判定する。範囲内なら割合を % にした文字列を作る", "引数": {"ratio": "検証データの割合（0 から 1 の小数）。int または float"}, "戻り値": "ok、problems、percent（「10%」の形の文字列。範囲外の時は空文字）を持つ dict", "エラー": {"TypeError": "ratio が数値でない、または bool である"}}
def neo_eval_split_check(ratio: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)):
        raise TypeError("ratio は数値で指定してください")

    problems = []
    percent = ""
    # NaN と無限大は範囲比較の前に問題にする（比較結果が意味を持たないため）
    if isinstance(ratio, float) and not math.isfinite(ratio):
        problems.append("検証データの割合は有限な数で指定してください")
    # 下限 1% は、検証データが極端に少なくなって評価が不安定になるのを防ぐため
    # 上限 50% は、学習データが半分未満になるのを防ぐため
    elif not (0.01 <= ratio <= 0.5):
        problems.append("検証データの割合は 0.01〜0.5 の範囲で指定してください")
    else:
        # 範囲内の時だけ表示文字列を作る（範囲外の値を表示すると誤解を招くため）
        percent = _format_percent(ratio)

    return {"ok": len(problems) == 0, "problems": problems, "percent": percent}


# {"責務": "割合を百分率の表示文字列にする", "処理": "10 倍ではなく 100 倍して小数第1位で四捨五入し、末尾の 0 を落として % を付ける", "引数": {"ratio": "0.01 以上 0.5 以下の割合"}, "戻り値": "「10%」「12.5%」の形の文字列", "エラー": {}}
def _format_percent(ratio: float) -> str:
    # 浮動小数の誤差を避けるため、文字列経由で Decimal に変換してから計算する
    value = Decimal(str(ratio)) * 100
    # 四捨五入は組み込みの round（偶数丸め）ではなく、0.5 を切り上げる ROUND_HALF_UP を使う
    rounded = value.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    # normalize で 10.0 を 1E+1 のような指数表記にしてしまうため、固定小数の形で出す
    return format(rounded.normalize(), "f") + "%"
