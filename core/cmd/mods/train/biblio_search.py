# 文献の検索（U2901）。利用者が手元に置いた BibTeX・CSV の文字列から、題名・著者・年に検索語を含む項目を探す。標準ライブラリだけで動く。外部の書誌データベースには接続しない。
# {"責務":{"module":"BibTeX と CSV の文字列を読み、検索語を含む項目を大文字小文字を区別せず返す"},
#  "処理":["入力の型・検索語・欄を検査する","BibTeX か CSV かを判定して項目を読む","欄の値に検索語を含む項目を集める"],
#  "引数":{},"戻り値":{},"副作用":{},
#  "エラー":{"ValueError":"検索語が空、欄が title・author・year 以外、入力が文字列でない時"}}

import csv
import io
import re

# 検索できる欄（これ以外は拒否する）
_FIELDS = ("title", "author", "year")
# 文献の項目を表す @種類{ の開始を探す正規表現
_ENTRY_START = re.compile(r"@([A-Za-z]+)\s*\{")
# 欄の名前と = の並びを探す正規表現（値の前の空白を含む）
_FIELD_START = re.compile(r"\s*([A-Za-z_]+)\s*=\s*")
# BibTeX の項目として扱わない種類（注釈・文字列定義・前置き）
_SKIP_TYPES = ("comment", "string", "preamble")


# {"責務":{"_clean":"欄の値から波括弧を外し、連続する空白を1つにそろえる"},
#  "処理":["波括弧を取り除く","空白の並びを1つの空白にする","前後の空白を除く"],
#  "引数":{"value":"読み取った欄の値"},
#  "戻り値":{"型":"str","値":"整えた値"},"副作用":{},"エラー":{}}
def _clean(value):
    # 波括弧は BibTeX の区切りなので、検索や表示では取り除く
    text = value.replace("{", "").replace("}", "")
    # 改行や連続する空白を1つの空白にそろえる
    return " ".join(text.split())


# {"責務":{"_read_delimited":"開き括弧の直後から対応する閉じ括弧までの本文を取り出す"},
#  "処理":["開き括弧と閉じ括弧の深さを数えながら進む","深さが0になった閉じ括弧の直前までを本文にする","閉じ括弧がなければ文字列の末尾までを本文にする"],
#  "引数":{"text":"対象の文字列","pos":"本文の開始位置（開き括弧の直後）","open_ch":"開き文字","close_ch":"閉じ文字"},
#  "戻り値":{"型":"tuple","値":"(本文, 閉じ文字の直後の位置)"},"副作用":{},"エラー":{}}
def _read_delimited(text, pos, open_ch, close_ch):
    # 入れ子の括弧に対応するため、深さを1から数える
    depth = 1
    i = pos
    while i < len(text):
        c = text[i]
        if c == open_ch:
            depth += 1
        elif c == close_ch:
            depth -= 1
            if depth == 0:
                return text[pos:i], i + 1
        i += 1
    # 閉じ括弧が無い時は末尾までを本文とする
    return text[pos:], len(text)


# {"責務":{"_parse_bibtex_fields":"BibTeX の項目の本文から欄の名前と値の辞書を作る"},
#  "処理":["欄の名前と = を探す","値が波括弧・引用符・裸の文字のどれかで読み取る","欄の名前を小文字にして辞書へ入れる"],
#  "引数":{"body":"項目の鍵より後の本文"},
#  "戻り値":{"型":"dict","値":"欄の名前から整えた値への辞書"},"副作用":{},"エラー":{}}
def _parse_bibtex_fields(body):
    fields = {}
    n = len(body)
    pos = 0
    while pos < n:
        m = _FIELD_START.match(body, pos)
        if not m:
            # 欄の形でない部分（区切りの , や空白）は1字進める
            pos += 1
            continue
        name = m.group(1).lower()
        pos = m.end()
        if pos < n and body[pos] == "{":
            value, pos = _read_delimited(body, pos + 1, "{", "}")
        elif pos < n and body[pos] == '"':
            # 引用符で囲まれた値は次の引用符までを本文にする
            end = body.find('"', pos + 1)
            if end < 0:
                end = n
            value = body[pos + 1:end]
            pos = end + 1
        else:
            # 波括弧も引用符もない値は次の , までを本文にする
            end = body.find(",", pos)
            if end < 0:
                end = n
            value = body[pos:end]
            pos = end
        fields[name] = _clean(value)
    return fields


# {"責務":{"_parse_bibtex":"BibTeX の全文から項目を読み、鍵・題名・著者・年の辞書の列にする"},
#  "処理":["@種類{ を順に探す","対応する閉じ括弧までを項目の本文として取り出す","鍵と欄の部分に分けて欄を読む","注釈・文字列定義・前置きは飛ばす"],
#  "引数":{"text":"BibTeX の全文"},
#  "戻り値":{"型":"list","値":"{key, title, author, year} の辞書の列"},
#  "副作用":{},"エラー":{}}
def _parse_bibtex(text):
    items = []
    pos = 0
    while True:
        m = _ENTRY_START.search(text, pos)
        if not m:
            break
        body, pos = _read_delimited(text, m.end(), "{", "}")
        if m.group(1).lower() in _SKIP_TYPES:
            continue
        # 鍵は最初の , までで、その後ろが欄の並びになる
        key, _, rest = body.partition(",")
        fields = _parse_bibtex_fields(rest)
        items.append(_make_item(key.strip(), fields))
    return items


# {"責務":{"_parse_csv":"CSV の全文を読み、先頭行を見出しとして項目の辞書の列にする"},
#  "処理":["CSV を行に分ける","先頭行を見出し（小文字・前後の空白を除いた名前）にする","空行は飛ばす","鍵が無い行は行番号を鍵にする"],
#  "引数":{"text":"CSV の全文"},
#  "戻り値":{"型":"list","値":"{key, title, author, year} の辞書の列"},
#  "副作用":{},"エラー":{}}
def _parse_csv(text):
    rows = list(csv.reader(io.StringIO(text)))
    if not rows:
        return []
    headers = [h.strip().lower() for h in rows[0]]
    items = []
    # 行番号は見出しの次の行を2行目として数える
    for line_no, row in enumerate(rows[1:], start=2):
        # 全部空の行は項目としない
        if not any(cell.strip() for cell in row):
            continue
        fields = {h: cell.strip() for h, cell in zip(headers, row)}
        key = fields.get("key") or fields.get("id") or ("行%d" % line_no)
        items.append(_make_item(key, fields))
    return items


# {"責務":{"_make_item":"鍵と欄の辞書から、検索結果1件の項目を作る"},
#  "処理":["題名・著者・年を欄の辞書から取り出す","無い欄は空文字にする"],
#  "引数":{"key":"項目の鍵","fields":"欄の名前から値への辞書"},
#  "戻り値":{"型":"dict","値":"{key, title, author, year}"},"副作用":{},"エラー":{}}
def _make_item(key, fields):
    return {
        "key": key,
        "title": fields.get("title", ""),
        "author": fields.get("author", ""),
        "year": fields.get("year", ""),
    }


# {"責務":{"search_biblio":"利用者の BibTeX・CSV の文字列から、検索語を欄の値に含む項目を返す"},
#  "処理":["入力・検索語・欄を検査する","BibTeX があれば BibTeX として、なければ CSV として読む","検索語を小文字にそろえて欄の値と比べ、含む項目を集める"],
#  "引数":{"text":"BibTeX または CSV の全文（文字列）","query":"検索語（空でない文字列）","field":"title・author・year のどれか"},
#  "戻り値":{"型":"list","値":"一致した項目の列。各項目は {key, title, author, year}。一致が無ければ空の列"},
#  "副作用":{},
#  "エラー":{"ValueError":"検索語が空、欄が title・author・year 以外、入力が文字列でない時"},
#  "補足":["大文字小文字は区別しない","外部の書誌データベースや通信は使わない"]}
def search_biblio(text, query, field):
    # 入力が文字列でなければ読めないので拒否する
    if not isinstance(text, str):
        raise ValueError("入力は文字列で指定してください")
    # 空の検索語は全件に一致してしまうため拒否する
    if not isinstance(query, str) or not query.strip():
        raise ValueError("検索語は空でない文字列で指定してください")
    # 検索できる欄以外は拒否する
    if field not in _FIELDS:
        raise ValueError("欄は title・author・year のどれかで指定してください: %r" % (field,))
    needle = query.strip().lower()
    # BibTeX の項目があれば BibTeX として読み、無ければ CSV として読む
    items = _parse_bibtex(text) if _ENTRY_START.search(text) else _parse_csv(text)
    return [item for item in items if needle in item[field].lower()]
