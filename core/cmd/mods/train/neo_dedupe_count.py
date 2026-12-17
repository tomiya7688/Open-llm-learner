# 判断: items が list でない場合と、要素に str 以外が1つでもあれば TypeError とする。空の list は（0, 0）を返す。
"""文字列の一覧から一意な件数と重複件数を数えるモジュール。外部接続・ファイル書き込み・GUI は行わない。"""


# {"責務": "文字列の一覧から一意な件数と重複した件数を数える", "処理": "全要素の型を先に検査し、初出を一意とし2件目以降を重複として数える", "引数": "items: 文字列の list", "戻り値": "(一意な件数, 重複した件数) の tuple", "エラー": "items が list でない、または要素に str 以外がある場合は TypeError", "補足": "空の list は (0, 0) を返す。比較は文字列の完全一致による"}
def dedupe_counts(items: list) -> tuple:
    # 型違いを途中で止めないよう、最初に全要素を検査する
    if not isinstance(items, list):
        raise TypeError("items は list で指定してください")
    for item in items:
        if not isinstance(item, str):
            raise TypeError("要素は str で指定してください")

    # 初出を一意として集め、2件目以降を重複として数える
    seen = set()
    duplicate_count = 0
    for item in items:
        if item in seen:
            duplicate_count += 1
        else:
            seen.add(item)
    return (len(seen), duplicate_count)
