# 判断: ページ数は件数を 1 ページ件数で割って切り上げる。件数 0 も「1 ページ」と表示する。型違い（bool を含む）は TypeError、範囲外は ValueError とする。
import math


# {"責務": "件数と 1 ページ件数からページ数を日本語の表示にする", "処理": "count を per_page で割って切り上げ、0 件のときは 1 ページとして「N ページ」を返す", "引数": {"count": "件数。0 以上の int", "per_page": "1 ページあたりの件数。1 以上の int"}, "戻り値": "表示用の文字列（例: 3 ページ）", "エラー": {"TypeError": "count または per_page が int でない（bool を含む）", "ValueError": "count が負、または per_page が 1 未満"}}
def neo_page_count_text(count: int, per_page: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if isinstance(per_page, bool) or not isinstance(per_page, int):
        raise TypeError("per_page は int で指定してください")
    # 値の範囲を確認する
    if count < 0:
        raise ValueError("count は 0 以上である必要があります")
    if per_page < 1:
        raise ValueError("per_page は 1 以上である必要があります")
    # 件数 0 でも 1 ページとして表示する
    pages = max(1, math.ceil(count / per_page))
    return f"{pages} ページ"
