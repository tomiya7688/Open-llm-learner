# 文献の参考文献行の作成（U2902）。U2901 の項目（題名・著者・年・掲載先）から、日本語の参考文献の一行を組み立てる。標準ライブラリだけで動く。
# {"責務":{"module":"文献の項目を「著者（年）．題名．掲載先．」の一行の書式にする"},
#  "処理":["項目の型と各欄を検査する","著者を「、」で連結する","掲載先があれば書式に加える"],
#  "引数":{},"戻り値":{},"副作用":{},
#  "エラー":{"ValueError":"項目が辞書でない、title が空、authors が文字列の列でない、year が 4 桁の数でない時"}}

# 書式で使う全角のピリオド（句点の代わりに区切る記号）
_FULL_STOP = "．"


# {"責務":{"_read_authors":"著者の列を検査し、空でない名前だけを前後の空白を除いて返す"},
#  "処理":["列でない・文字列を含む場合は拒否する","各要素の前後の空白を除く","空の名前は除く"],
#  "引数":{"authors":"著者の列（文字列の列）"},
#  "戻り値":{"型":"list","値":"空でない著者名の列"},
#  "副作用":{},
#  "エラー":{"ValueError":"authors が列でない、または要素が文字列でない時"}}
def _read_authors(authors):
    # 文字列そのものは1人分の名前として扱わず、列だけを受け付ける
    if isinstance(authors, str) or not isinstance(authors, (list, tuple)):
        raise ValueError("authors は文字列の列で指定してください")
    names = []
    for name in authors:
        if not isinstance(name, str):
            raise ValueError("authors の要素は文字列で指定してください")
        # 空の名前は書式に出さない
        if name.strip():
            names.append(name.strip())
    return names


# {"責務":{"_read_year":"発行年が 4 桁の整数（1000 から 9999）かを検査する"},
#  "処理":["真偽値と整数以外は拒否する","1000 から 9999 の範囲か確かめる"],
#  "引数":{"year":"発行年"},
#  "戻り値":{"型":"int","値":"検査を通った年"},
#  "副作用":{},
#  "エラー":{"ValueError":"year が整数でない、または 4 桁でない時"}}
def _read_year(year):
    # True や False は整数として扱わない
    if isinstance(year, bool) or not isinstance(year, int):
        raise ValueError("year は 4 桁の整数で指定してください")
    # 4 桁の範囲（1000 から 9999）に限る
    if not (1000 <= year <= 9999):
        raise ValueError("year は 4 桁の整数で指定してください: %r" % (year,))
    return year


# {"責務":{"format_reference":"文献の項目から、「著者（年）．題名．掲載先．」の一行の参考文献を作る"},
#  "処理":["item が辞書か確かめる","title・authors・year を検査する","venue が無ければ掲載先を省く","著者を「、」で連結して一行にする"],
#  "引数":{"item":"{title（空でない文字列）, authors（文字列の列）, year（4 桁の数）, venue（省略可、文字列）} の辞書"},
#  "戻り値":{"型":"str","値":"参考文献の一行。著者が空なら「（年）．題名．」の形になる"},
#  "副作用":{},
#  "エラー":{"ValueError":"item が辞書でない、title が空、authors・year・venue の形が不正な時"},
#  "補足":["著者が無い場合は著者の部分を空にして、年から始める","掲載先が空文字なら省く"]}
def format_reference(item):
    # 項目は辞書で受け取る
    if not isinstance(item, dict):
        raise ValueError("item は辞書で指定してください")
    title = item.get("title")
    # 題名は空でない文字列でなければ書式が作れない
    if not isinstance(title, str) or not title.strip():
        raise ValueError("title は空でない文字列で指定してください")
    names = _read_authors(item.get("authors"))
    year = _read_year(item.get("year"))
    # 掲載先は省略可能。与えられた時だけ文字列であることを確かめる
    venue = item.get("venue")
    if venue is not None and not isinstance(venue, str):
        raise ValueError("venue は文字列で指定してください")
    venue_text = venue.strip() if venue else ""
    # 著者は「、」で連結し、無ければ年から始める
    head = "、".join(names)
    line = ("%s（%d）" % (head, year) if head else "（%d）" % year) + _FULL_STOP
    line += title.strip() + _FULL_STOP
    if venue_text:
        line += venue_text + _FULL_STOP
    return line
