"""文献の一覧を BibTeX の文字列にする（bibtex_out.to_bibtex）を、パラメータ辞書から呼び出す薄い配線モジュール（U2004）。

key と type の形式検査と本文のエスケープは bibtex_out に任せ、ここでは入力の形（dict・キーの有無・型）の検査と呼び出しだけを行う。
標準ライブラリと bibtex_out のみに依存する。
"""

from bibtex_out import to_bibtex


# 配線された処理の識別名。
OP_NAME = "utility_bibtex_out_op"

# 必須のキー。欠けていれば ValueError にする。
_REQUIRED_KEYS = ("entries",)

# 各文献に必須の項目。key と type の形式は bibtex_out が検査する。
_ENTRY_REQUIRED = ("key", "type", "title", "year")


# {"責務":"一件の文献の形（dict・必須項目・型）を検査する",
#  "処理":["文献が dict か確かめる","必須項目（key・type・title・year）の有無を検査する","title と key と type が文字列かを確かめる","year が文字列か整数（真偽値を除く）かを確かめる","authors があれば文字列の list かを確かめる"],
#  "引数":{"entry":"一件の文献の dict","index":"エラー文に出す番号（1 から）"},
#  "戻り値":{"型":"なし"},
#  "副作用":"なし",
#  "エラー":{"ValueError":"文献が dict でない、必須項目が無い、型が違う時"}}
def _check_entry(entry, index):
    # 文献は dict で渡す（項目の名前で値を取り出すため）。
    if not isinstance(entry, dict):
        raise ValueError(f"文献 {index} は dict で指定してください")

    # 必須項目が揃っているかを確かめる。
    missing = [key for key in _ENTRY_REQUIRED if key not in entry]
    if missing:
        raise ValueError(f"文献 {index} に必要な項目がありません: " + ", ".join(missing))

    # key・type・title は文字列で渡す（形式の細かい検査は bibtex_out に任せる）。
    for key in ("key", "type", "title"):
        if not isinstance(entry[key], str):
            raise ValueError(f"文献 {index} の {key} は文字列で指定してください")

    # year は文字列か整数で渡す。真偽値は年として扱わない。
    year = entry["year"]
    if isinstance(year, bool) or not isinstance(year, (str, int)):
        raise ValueError(f"文献 {index} の year は文字列か整数で指定してください")

    # authors は省略できる。あれば文字列の list にする。
    if "authors" in entry:
        authors = entry["authors"]
        if not isinstance(authors, list) or not all(isinstance(a, str) for a in authors):
            raise ValueError(f"文献 {index} の authors は文字列の list で指定してください")


# {"責務":"パラメータ辞書を受け取り、to_bibtex の結果を bibtex キーに入れて返す",
#  "処理":["params が dict か確認する","必須キー（entries）の有無を検査する","entries が list かを確かめ、各件の形を _check_entry で検査する","to_bibtex を呼ぶ","結果を {\"bibtex\": 結果} で返す"],
#  "引数":{"params":"dict。キー entries（{key, type, title, year, authors（省略可）} の list）を含む"},
#  "戻り値":"{\"bibtex\": BibTeX の文字列} の dict。entries が空なら空の文字列",
#  "副作用":"なし。params を変更しない",
#  "エラー":{"TypeError":"params が dict でない場合","ValueError":"entries が無い・list でない場合、または文献の形や key・type の形式が不正な場合"}}
def run(params: dict) -> dict:
    # 辞書かどうかを先に確かめる。
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください")

    # 必須キーが揃っているかを確かめる。
    missing = [key for key in _REQUIRED_KEYS if key not in params]
    if missing:
        raise ValueError("params に必要なキーがありません: " + ", ".join(missing))

    # 文献の一覧の型を確かめ、各件の形を検査する。
    entries = params["entries"]
    if not isinstance(entries, list):
        raise ValueError("entries は list（文献の dict）で指定してください")
    for index, entry in enumerate(entries, start=1):
        _check_entry(entry, index)

    # 文献の一覧をそのまま渡し、結果を bibtex に入れて返す。params 自体は書き換えない。
    return {"bibtex": to_bibtex(entries)}
