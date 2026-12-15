# 書誌の応答の一件（crossref_query.parse_response の辞書）から BibTeX の一件を作る（U3508）。標準ライブラリだけで動く。
# {"責務":{"module":"書誌の項目（題名・著者・年・DOI）から、著者の姓と年を鍵にした BibTeX の一件を作る"},
#  "処理":["項目の型と各欄を検査する（波括弧の入った値は拒否する）","著者の姓と年から鍵を作る","題名・著者・年・DOI のうち値のあるものを書く"],
#  "引数":{},"戻り値":{},"副作用":{},
#  "エラー":{"ValueError":"項目が辞書でない、題名が空、著者・年・DOI の型が不正、値に波括弧がある時"},
#  "補足":["書式は biblio_format と同じく、値のない欄は書かない","出力の末尾に改行は付けない"]}
import re

# 鍵に使えない文字（英数字と日本語などの文字以外）を取り除くための規則
_KEY_CHAR_RE = re.compile(r"[^\w]")

# 年の範囲（biblio_format と同じく 4 桁の数）
_YEAR_MIN = 1000
_YEAR_MAX = 9999


# {"責務":{"_check_no_braces":"値に波括弧が無いことを確かめる"},
#  "処理":["文字列に { か } があれば拒否する"],
#  "引数":{"value":"検査する文字列","name":"エラー文に使う欄の名前"},
#  "戻り値":{"型":"str","値":"検査を通った文字列"},
#  "副作用":{},
#  "エラー":{"ValueError":"波括弧を含む時"}}
def _check_no_braces(value, name):
    # 波括弧は BibTeX の区切りと衝突するので値に含めない
    if "{" in value or "}" in value:
        raise ValueError("%s に波括弧は使えません: %r" % (name, value))
    return value


# {"責務":{"_read_title":"題名を検査し、前後の空白を除いて返す"},
#  "処理":["文字列でなければ拒否する","空白だけの題名を拒否する","波括弧を拒否する"],
#  "引数":{"title":"題名"},
#  "戻り値":{"型":"str","値":"前後の空白を除いた題名"},
#  "副作用":{},
#  "エラー":{"ValueError":"題名が文字列でない、空、または波括弧を含む時"}}
def _read_title(title):
    if not isinstance(title, str) or not title.strip():
        raise ValueError("title は空でない文字列で指定してください")
    return _check_no_braces(title.strip(), "title")


# {"責務":{"_read_authors":"著者の列を検査し、空でない名前だけを前後の空白を除いて返す"},
#  "処理":["None は空の列とみなす","列でない・文字列を含む場合は拒否する","各名前の波括弧を拒否し、空の名前は除く"],
#  "引数":{"authors":"著者の列（文字列の列）。欠けた時は None"},
#  "戻り値":{"型":"list","値":"空でない著者名の列"},
#  "副作用":{},
#  "エラー":{"ValueError":"authors が列でない、要素が文字列でない、または波括弧を含む時"}}
def _read_authors(authors):
    # 欠けた著者は空の列として扱う
    if authors is None:
        return []
    # 文字列そのものは 1 人分の名前として扱わず、列だけを受け付ける
    if isinstance(authors, str) or not isinstance(authors, (list, tuple)):
        raise ValueError("authors は文字列の列で指定してください")
    names = []
    for name in authors:
        if not isinstance(name, str):
            raise ValueError("authors の要素は文字列で指定してください")
        if name.strip():
            names.append(_check_no_braces(name.strip(), "authors"))
    return names


# {"責務":{"_read_year":"年を検査する（None と空文字は年なしとし、4 桁の整数か 4 桁の数字の文字列を整数にする）"},
#  "処理":["None と空文字は None を返す","bool・整数・数字の文字列以外を拒否する","1000 から 9999 の範囲か確かめる"],
#  "引数":{"year":"発行年"},
#  "戻り値":{"型":"int または None","値":"検査を通った年（無い時は None）"},
#  "副作用":{},
#  "エラー":{"ValueError":"年の型が不正、または 4 桁でない時"}}
def _read_year(year):
    if year is None or year == "":
        return None
    # 応答の年は文字列で来る場合があるので、4 桁の数字なら整数に直す
    if isinstance(year, str) and year.strip().isdigit():
        year = int(year.strip())
    if isinstance(year, bool) or not isinstance(year, int):
        raise ValueError("year は 4 桁の整数で指定してください")
    if not (_YEAR_MIN <= year <= _YEAR_MAX):
        raise ValueError("year は 4 桁の整数で指定してください: %r" % (year,))
    return year


# {"責務":{"_read_doi":"DOI を検査する（None と空文字は無しとし、前後の空白を除く）"},
#  "処理":["None と空文字は None を返す","文字列でなければ拒否する","波括弧を拒否する"],
#  "引数":{"doi":"DOI の文字列"},
#  "戻り値":{"型":"str または None","値":"検査を通った DOI（無い時は None）"},
#  "副作用":{},
#  "エラー":{"ValueError":"DOI が文字列でない、または波括弧を含む時"}}
def _read_doi(doi):
    if doi is None or doi == "":
        return None
    if not isinstance(doi, str):
        raise ValueError("doi は文字列で指定してください")
    doi = doi.strip()
    if not doi:
        return None
    return _check_no_braces(doi, "doi")


# {"責務":{"_surname":"著者名から姓を取り出し、鍵に使えない文字を除く"},
#  "処理":["「姓, 名」の形なら、カンマより前を姓とする","それ以外は空白で区切った最後の語を姓とする","鍵に使えない文字を除く"],
#  "引数":{"name":"著者名（空でない文字列）"},
#  "戻り値":{"型":"str","値":"鍵に使う姓（英数字と日本語の文字だけ。空の時もある）"},
#  "副作用":{},"エラー":{}}
def _surname(name):
    if "," in name:
        family = name.split(",", 1)[0].strip()
    else:
        words = name.split()
        family = words[-1] if words else ""
    return _KEY_CHAR_RE.sub("", family)


# {"責務":{"_make_key":"最初の著者の姓と年から BibTeX の鍵を作る"},
#  "処理":["最初の著者の姓を取り出す（著者が無いか姓が空なら anon）","年が無い時は nd とする","姓と年を連結する"],
#  "引数":{"names":"空でない著者名の列","year":"年（無い時は None）"},
#  "戻り値":{"型":"str","値":"BibTeX の鍵（空白と記号を含まない）"},
#  "副作用":{},"エラー":{}}
def _make_key(names, year):
    surname = _surname(names[0]) if names else ""
    if not surname:
        surname = "anon"
    suffix = str(year) if year is not None else "nd"
    return surname + suffix


# {"責務":{"to_bibtex":"書誌の項目から、著者の姓と年を鍵にした BibTeX の一件の文字列を作る"},
#  "処理":["項目が辞書か確かめる","題名・著者・年・DOI を検査する","鍵を作る","値のある欄だけを「欄 = {値}」の行にして並べる"],
#  "引数":{"item":"{title（空でない文字列）, authors（文字列の列、省略可）, year（4 桁の整数か数字の文字列、省略可）, doi（省略可）} の辞書"},
#  "戻り値":{"型":"str","値":"@article{鍵, ...} の BibTeX の一件（末尾に改行を付けない）"},
#  "副作用":{},
#  "エラー":{"ValueError":"item が辞書でない、題名が空、著者・年・DOI の型が不正、値に波括弧がある時"},
#  "補足":["著者は「 and 」で連結する","値が無い欄（著者・年・DOI）は書かない","年が無い時の鍵は nd、著者が無い時の鍵は anon を使う"]}
def to_bibtex(item):
    # 項目は辞書で受け取る
    if not isinstance(item, dict):
        raise ValueError("item は辞書で指定してください")
    title = _read_title(item.get("title"))
    names = _read_authors(item.get("authors"))
    year = _read_year(item.get("year"))
    doi = _read_doi(item.get("doi"))

    key = _make_key(names, year)
    # 欄は題名から順に書き、値の無いものは省く
    fields = [("title", title)]
    if names:
        fields.append(("author", " and ".join(names)))
    if year is not None:
        fields.append(("year", str(year)))
    if doi is not None:
        fields.append(("doi", doi))
    body = ",\n".join("  %s = {%s}" % (k, v) for k, v in fields)
    return "@article{%s,\n%s\n}" % (key, body)
