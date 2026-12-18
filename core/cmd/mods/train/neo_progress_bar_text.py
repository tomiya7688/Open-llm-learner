# 判断: 埋める数は整数に切り捨てる（100% のときだけ全て埋まり、途中では完了と誤解させない）。割合は 0〜100、幅は 4〜40 の int に限る。範囲外は ValueError、型違い（bool を含む）は TypeError とする。
import math


# {"責務": "割合を「[####....] NN%」の形の進捗バーの文字列にする", "処理": "割合と幅から埋める数を切り捨てで求め、「#」と「.」で幅を埋めて割合の数字を付ける", "引数": {"percent": "割合。0〜100 の int", "width": "バーの幅（文字数）。4〜40 の int"}, "戻り値": "進捗バーの一行文字列", "エラー": {"TypeError": "percent または width が int でない（bool を含む）", "ValueError": "percent が 0〜100 の範囲外、または width が 4〜40 の範囲外"}}
def neo_progress_bar_text(percent: int, width: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(percent, bool) or not isinstance(percent, int):
        raise TypeError("percent は int で指定してください")
    if isinstance(width, bool) or not isinstance(width, int):
        raise TypeError("width は int で指定してください")
    # 値の範囲を確認する
    if percent < 0 or percent > 100:
        raise ValueError("percent は 0〜100 である必要があります")
    if width < 4 or width > 40:
        raise ValueError("width は 4〜40 である必要があります")
    # 埋める数は切り捨てで求める
    filled = math.floor(percent * width / 100)
    # 「#」で埋めた部分と「.」の残りを並べる
    bar = "#" * filled + "." * (width - filled)
    return f"[{bar}] {percent}%"
