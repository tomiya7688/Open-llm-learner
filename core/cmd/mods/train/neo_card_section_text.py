# 判断: 章の数は渡された一覧の件数で数える。型違いは TypeError、空の一覧は章が無いため ValueError にする。


# {"責務": "章のタイトル一覧から章数の表示を作る", "処理": "list 型と各要素の str 型を確認し、空でないことを調べる。件数を「章 N」の形にする", "引数": {"titles": "章のタイトルの一覧（list[str]）。空でないこと"}, "戻り値": "章数の表示（例: 章 3）", "エラー": {"TypeError": "titles が list でない、または要素が str でない", "ValueError": "titles が空"}}
def card_section_text(titles: list[str]) -> str:
    # 型を先に確認する（tuple などの別の列は受け付けない）
    if not isinstance(titles, list):
        raise TypeError("titles は list で指定してください")
    for title in titles:
        if not isinstance(title, str):
            raise TypeError("章のタイトルは str で指定してください")
    # 空の一覧は章が無いので拒否する
    if len(titles) == 0:
        raise ValueError("章のタイトルは一件以上必要です")
    return "章 " + str(len(titles))
