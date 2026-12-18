# 判断: 埋める数は小数の誤差を丸めてから切り捨てる（0.29 × 100 のような誤差で一つ少なく埋まるのを防ぐ）。割合は 0〜1 の float、幅は 1〜40 の int に限る。範囲外は ValueError、型違い（bool を含む）は TypeError とする。
import math


# {"責務":"割合と幅から「#」と「-」の棒の文字列を作る","処理":"割合と幅の積を誤差を丸めてから切り捨て、その数だけ「#」を並べ残りを「-」で埋める","引数":{"ratio":"進みの割合（float 0〜1）","width":"棒の幅（文字数、int 1〜40）"},"戻り値":"「#」と「-」からなる幅の文字数の棒","エラー":{"TypeError":"ratio が float でない、または width が int でない（bool を含む）","ValueError":"ratio が 0〜1 の範囲外、または width が 1〜40 の範囲外"}}
def neo_progress_bar_text_u9054(ratio: float, width: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(ratio, bool) or not isinstance(ratio, float):
        raise TypeError("ratio は float で指定してください")
    if isinstance(width, bool) or not isinstance(width, int):
        raise TypeError("width は int で指定してください")
    # 値の範囲を確認する（NaN も範囲外になる）
    if not 0.0 <= ratio <= 1.0:
        raise ValueError("ratio は 0〜1 である必要があります")
    if width < 1 or width > 40:
        raise ValueError("width は 1〜40 である必要があります")
    # 小数の誤差を丸めてから切り捨てて埋める数を求める
    filled = math.floor(round(ratio * width, 9))
    return "#" * filled + "-" * (width - filled)
