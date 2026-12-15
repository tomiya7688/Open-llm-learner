# 書誌検索の要求の組立と応答の解析（U3502）。通信は行わず、問い合わせの文字列と応答の解釈だけを作る。
# 標準ライブラリ（json・unicodedata・urllib.parse）だけを使う。利用者のメールアドレスなどは要求に入れない。
import json
import unicodedata
from urllib.parse import urlencode


# 検索語の長さの上限と、一度に取る件数の範囲。
_MAX_TITLE = 300
_MAX_AUTHOR = 200
_MAX_ROWS = 100


# {"責務":"検索語を検査し、前後の空白を除いた文字列にする（空・長すぎ・制御文字を拒否する）",
#  "処理":["None は空として扱い、文字列でなければ拒否する","前後の空白を除く","必須の語が空なら拒否する","上限より長い語、制御文字（Cc）を含む語を拒否する"],
#  "引数":{"value":"検査する語","name":"エラー文に使う項目名","limit":"長さの上限（文字数）","required":"空を許さないか"},
#  "戻り値":{"str":"検査して整えた語（空を許す場合は空文字もある）"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"文字列でない、必須なのに空、上限超え、制御文字を含む場合"}}
def _text(value, name, limit, required):
    if value is None:
        value = ""
    if not isinstance(value, str):
        raise ValueError("%s は文字列で指定してください" % name)
    value = value.strip()
    if required and value == "":
        raise ValueError("%s は空にできません" % name)
    if len(value) > limit:
        raise ValueError("%s は %d 文字以内にしてください" % (name, limit))
    # 改行やタブなどの制御文字は検索語として不正なので拒否する
    if any(unicodedata.category(ch) == "Cc" for ch in value):
        raise ValueError("%s に制御文字は使えません" % name)
    return value


# {"責務":"取得件数（rows）を検査する（bool を拒否し、1 から 100 の整数に限る）",
#  "処理":["bool と int 以外を拒否する","1 から 100 の範囲を確かめる"],
#  "引数":{"rows":"取得件数"},
#  "戻り値":{"int":"検査を通った件数"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"int でない、bool、範囲外の場合"}}
def _rows(rows):
    # bool は int の一種だが、件数としては扱わない
    if isinstance(rows, bool) or not isinstance(rows, int):
        raise ValueError("rows は整数で指定してください")
    if not 1 <= rows <= _MAX_ROWS:
        raise ValueError("rows は 1 から %d の範囲にしてください" % _MAX_ROWS)
    return rows


# {"責務":"書誌の検索語と件数から、検索の問い合わせ文字列（クエリ部分）を組み立てる",
#  "処理":["title を必須の語として検査する","author は省略可の語として検査する（空なら項目を付けない）","rows を 1 から 100 の整数として検査する","bibliographic・author・rows の順に urlencode で並べる"],
#  "引数":{"title":"論文などの題名（必須）","author":"著者名（省略可、空文字なら付けない）","rows":"取得する件数（1 から 100）"},
#  "戻り値":{"str":"例 query.bibliographic=...&rows=5 の形の問い合わせ文字列"},
#  "副作用":"なし（通信はしない）",
#  "エラー":{"ValueError":"title が空・上限超え・制御文字、author が上限超え・制御文字、rows が範囲外の場合"},
#  "補足":["利用者のメールアドレスや個人情報は要求に入れない","URL の先頭（ホスト名）は含めない"]}
def build_query(title, author, rows):
    t = _text(title, "title", _MAX_TITLE, required=True)
    a = _text(author, "author", _MAX_AUTHOR, required=False)
    n = _rows(rows)

    params = [("query.bibliographic", t)]
    if a:
        params.append(("query.author", a))
    params.append(("rows", str(n)))
    return urlencode(params)


# {"責務":"項目の値を文字列として取り出す（文字列でなければ空文字にする）",
#  "処理":["文字列なら前後の空白を除いて返す","それ以外は空文字を返す"],
#  "引数":{"v":"項目の値（欠けていれば None）"},
#  "戻り値":{"str":"取り出した文字列。取れない時は空文字"},
#  "副作用":"なし",
#  "エラー":{}}
def _as_text(v):
    if isinstance(v, str):
        return v.strip()
    return ""


# {"責務":"題名の項目（文字列の列、または文字列）から最初の題名を取り出す",
#  "処理":["文字列ならそのまま整える","列なら最初の文字列を使う","取れなければ空文字を返す"],
#  "引数":{"v":"題名の値（list か文字列、欠けていれば None）"},
#  "戻り値":{"str":"題名。取れない時は空文字"},
#  "副作用":"なし",
#  "エラー":{}}
def _title(v):
    if isinstance(v, list) and v:
        return _as_text(v[0])
    return _as_text(v)


# {"責務":"著者の一人を「姓, 名」の文字列にする（姓と名の一方だけなら、その一方を使う）",
#  "処理":["辞書でなければ空文字を返す","family と given を文字列として取り出す","両方あれば「姓, 名」、一方だけならその一方、どちらも無ければ name を使う"],
#  "引数":{"a":"著者の辞書（family・given・name の項目を持つことがある）"},
#  "戻り値":{"str":"著者名。取れない時は空文字"},
#  "副作用":"なし",
#  "エラー":{}}
def _author_name(a):
    if not isinstance(a, dict):
        return ""
    family = _as_text(a.get("family"))
    given = _as_text(a.get("given"))
    if family and given:
        return "%s, %s" % (family, given)
    return family or given or _as_text(a.get("name"))


# {"責務":"発行日の年を文字列で取り出す（issued の date-parts の先頭の年）",
#  "処理":["issued が辞書で date-parts の列があるか確かめる","先頭の列の先頭の要素を int として読み、年の文字列にする","取れなければ空文字を返す"],
#  "引数":{"issued":"issued の辞書（date-parts を持つことがある）"},
#  "戻り値":{"str":"年（例 2020）。取れない時は空文字"},
#  "副作用":"なし",
#  "エラー":{}}
def _year(issued):
    if not isinstance(issued, dict):
        return ""
    parts = issued.get("date-parts")
    if not isinstance(parts, list) or not parts or not isinstance(parts[0], list) or not parts[0]:
        return ""
    y = parts[0][0]
    # bool は年として扱わない
    if isinstance(y, int) and not isinstance(y, bool):
        return str(y)
    return ""


# {"責務":"応答の一項目（辞書）を {title, authors, year, doi} に変換する。欠けた項目は空として扱う",
#  "処理":["題名を _title で取り出す","著者を _author_name で並べ、空の名前は除く","年を _year で取り出す","DOI を文字列として取り出す"],
#  "引数":{"item":"応答の items の一要素（辞書）"},
#  "戻り値":{"dict":"{\"title\": str, \"authors\": [str], \"year\": str, \"doi\": str}"},
#  "副作用":"なし",
#  "エラー":{}}
def _item(item):
    authors = []
    raw = item.get("author")
    if isinstance(raw, list):
        for a in raw:
            name = _author_name(a)
            if name:
                authors.append(name)
    return {
        "title": _title(item.get("title")),
        "authors": authors,
        "year": _year(item.get("issued")),
        "doi": _as_text(item.get("DOI")),
    }


# {"責務":"Crossref の応答の JSON 文字列から、message.items の各項目を {title, authors, year, doi} の列にする",
#  "処理":["文字列でなければ ValueError にする","json で解析し、不正な JSON は ValueError にする","message.items が列であることを確かめる","各項目が辞書であることを確かめ、_item で変換する"],
#  "引数":{"json_text":"Crossref の応答の JSON 文字列"},
#  "戻り値":{"list":"項目の列。各項目は {\"title\", \"authors\", \"year\", \"doi\"}。欠けた項目は空"},
#  "副作用":"なし（通信はしない）",
#  "エラー":{"ValueError":"文字列でない、JSON として不正、message.items が無い・列でない、項目が辞書でない場合"},
#  "補足":["項目が無い（items が空の列）時は空の列を返す"]}
def parse_response(json_text):
    if not isinstance(json_text, str):
        raise ValueError("json_text は文字列で指定してください")
    try:
        data = json.loads(json_text)
    except json.JSONDecodeError as e:
        raise ValueError("応答の JSON が不正です: %s" % e)

    message = data.get("message") if isinstance(data, dict) else None
    items = message.get("items") if isinstance(message, dict) else None
    if not isinstance(items, list):
        raise ValueError("応答に message.items の列がありません")

    out = []
    for it in items:
        if not isinstance(it, dict):
            raise ValueError("items の各項目は辞書で指定してください")
        out.append(_item(it))
    return out
