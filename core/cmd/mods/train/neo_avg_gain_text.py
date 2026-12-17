# 判断: 損失の改善量は隣り合う差の平均（末尾 - 先頭）÷（件数 - 1）とし、小数第3位で表示する。負のゼロは 0.000 に直す。
import math


# {"責務": "直近の損失の平均の改善量を一行の日本語にする", "処理": "隣り合う損失の差の平均を求め、小数第3位で「平均 -0.012/ステップ」の形にする", "引数": {"losses": "損失の数値（float または int）のリスト。2 件以上"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "losses が list でない、または要素が数値でない（bool を含む）", "ValueError": "要素が 2 件未満、または有限でない値を含む"}}
def avg_gain_text(losses: list) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if not isinstance(losses, list):
        raise TypeError("losses は list で指定してください")
    for value in losses:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError("losses の要素は数値で指定してください")
    # 件数と値の範囲を確認する
    if len(losses) < 2:
        raise ValueError("losses は 2 件以上必要です")
    if any(not math.isfinite(float(value)) for value in losses):
        raise ValueError("losses は有限な値である必要があります")
    # 隣り合う差の平均は（末尾 - 先頭）÷（件数 - 1）と同じ値になる
    gain = (float(losses[-1]) - float(losses[0])) / (len(losses) - 1)
    # 負のゼロを避けて小数第3位で表示する
    text = f"{gain + 0.0:.3f}"
    if text == "-0.000":
        text = "0.000"
    return f"平均 {text}/ステップ"
