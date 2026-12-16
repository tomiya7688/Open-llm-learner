# 書式のひな形の検索と必須語の一覧（第十四陣・U4134、U4136）。ひな形の名前と語の一覧に部分一致の検索をかけ、ひな形ごとに埋める語の一覧を返す。templates.TEMPLATES だけを読み、外部へ通信せず、ファイルも書かない。
# {"責務":{"template_search":"ひな形の名前と語を部分一致で検索し、ひな形ごとに埋める語の一覧を返す"},
#  "処理":["検索語を大文字小文字の区別なしで、名前と語に部分一致させる","本文の {語} を出現順に並べて、埋める語の一覧にする"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"なし","通信":"なし"}}
import templates


# {"責務":{"_fold":"大文字小文字の区別をなくす比較用の文字列を作る"},
#  "処理":["str.casefold で比較用の形にする"],
#  "引数":{"text":"比較する文字列"},
#  "戻り値":{"型":"str","内容":"casefold した文字列"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{}}
def _fold(text):
    # 大文字小文字の違いを無くして比べるため、casefold を使う
    return text.casefold()


# {"責務":{"search_templates":"ひな形の名前か語に検索語を部分一致で含むひな形の名前を、登録の順に返す"},
#  "処理":["検索語が文字列か確かめる","名前と各語を casefold して、検索語を含むか調べる","一致したひな形の名前を登録の順に集める"],
#  "引数":{"query":"検索する文字列（空の文字列なら全てのひな形に一致する）"},
#  "戻り値":{"型":"list","内容":"一致したひな形の名前（str）の一覧。一致が無ければ空のリスト"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"ValueError":"検索語が文字列でない時"}}
def search_templates(query):
    if not isinstance(query, str):
        raise ValueError("検索語は文字列にしてください")
    needle = _fold(query)
    found = []
    for name, item in templates.TEMPLATES.items():
        # 名前と語のどちらかに含まれれば一致とする
        if needle in _fold(name):
            found.append(name)
            continue
        if any(needle in _fold(slot) for slot in item["slots"]):
            found.append(name)
    return found


# {"責務":{"_slots_in_body":"本文に現れる差し込みの語を、最初に現れた順に重複なしで取り出す"},
#  "処理":["templates の語の形で本文から語を順に取り出す","同じ語が二度目以降に現れたら捨てる"],
#  "引数":{"body":"ひな形の本文"},
#  "戻り値":{"型":"list","内容":"差し込みの語（str）の一覧。語が無ければ空のリスト"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{}}
def _slots_in_body(body):
    seen = []
    for match in templates._SLOT_RE.finditer(body):
        slot = match.group(1)
        # 同じ語は一度だけ一覧に入れる（埋める語は重複しても一つ）
        if slot not in seen:
            seen.append(slot)
    return seen


# {"責務":{"required_slots":"指定したひな形で埋める必要のある語の一覧を、本文に現れる順に返す"},
#  "処理":["名前が文字列で、ひな形の一覧にあるか調べ、無ければ ValueError","本文から語を出現順に重複なしで取り出す"],
#  "引数":{"name":"ひな形の名前（templates.TEMPLATES の鍵）"},
#  "戻り値":{"型":"list","内容":"埋める語（str）の一覧。語が無いひな形では空のリスト"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"ValueError":"名前が文字列でない、またはひな形の一覧に無い時"}}
def required_slots(name):
    if not isinstance(name, str) or name not in templates.TEMPLATES:
        raise ValueError("未知のひな形の名前です: %r" % (name,))
    return _slots_in_body(templates.TEMPLATES[name]["body"])
