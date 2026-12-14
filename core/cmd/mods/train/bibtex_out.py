# 文献の引用形式（BibTeX）を組み立てる関数（U2004）。標準ライブラリだけで動く。
# {"責務":{"module":"文献の一覧を BibTeX の文字列へ変換する。key の検査と本文のエスケープを行う"},
#  "処理":["key を英数字と _- だけで検査する","type を英字だけで検査する","著者を and で区切り、本文の波括弧と改行をエスケープする","項目を BibTeX の書式で並べる"],
#  "引数":{},"戻り値":{},"副作用":{},"エラー":{"ValueError":"key または type の形式が不正な時"}}

import re

# key に使えるのは英数字と _- だけ（BibTeX の引用キーとして安全な範囲）
_KEY_PATTERN = re.compile(r"^[A-Za-z0-9_-]+$")
# type（@article などの種類名）は英字だけを許す
_TYPE_PATTERN = re.compile(r"^[A-Za-z]+$")


# {"責務":{"_escape_value":"BibTeX の値の本文で、波括弧と改行を安全な形にする"},
#  "処理":["波括弧の前に \\ を付けて \\{ \\} にする","改行を空白にする"],
#  "引数":{"text":"エスケープする本文"},
#  "戻り値":{"型":"str","値":"エスケープ後の本文"},"副作用":{},"エラー":{}}
def _escape_value(text):
    # 文字列へ揃える（数値の年などが来ても壊れないようにする）
    s = str(text)
    # 波括弧は BibTeX の区切りと衝突するため、直前に \ を付けて文字として扱わせる
    s = s.replace("{", "\\{").replace("}", "\\}")
    # 改行は1行の値にそろえるため空白へ変える
    s = s.replace("\r\n", " ").replace("\r", " ").replace("\n", " ")
    return s


# {"責務":{"_check_key":"引用キーが英数字と _- だけで成り立つか検査する"},
#  "処理":["文字列でなければ拒否する","正規表現で英数字と _- だけか確かめる"],
#  "引数":{"key":"検査する引用キー"},
#  "戻り値":{"型":"なし"},"副作用":{},"エラー":{"ValueError":"key が空、または英数字と _- 以外を含む時"}}
def _check_key(key):
    # 文字列以外は形式不正として扱う
    if not isinstance(key, str) or not _KEY_PATTERN.match(key):
        raise ValueError("key は英数字と _- だけで指定してください: %r" % (key,))


# {"責務":{"to_bibtex":"文献の一覧を BibTeX の文字列（項目ごとに1件のエントリ）へ変換する"},
#  "処理":["一覧の各要素について key と type を検査する","著者を and で連結し、本文をエスケープする","@type{key, の行と各項目の行を組み立てる","エントリごとに改行を入れて連結する","空の一覧なら空文字列を返す"],
#  "引数":{"entries":"{key, type, title, authors（文字列の一覧）, year} の辞書の一覧"},
#  "戻り値":{"型":"str","値":"BibTeX の本文。空の一覧なら空文字列"},
#  "副作用":{},
#  "エラー":{"ValueError":"key または type の形式が不正な時"},
#  "補足":["本文の波括弧と改行をエスケープする。バックスラッシュ自体は変換しない","authors が空なら author の行を出さない"]}
def to_bibtex(entries):
    # 出力の各エントリを入れる一覧（空の一覧なら何も入らず空文字列になる）
    blocks = []
    for entry in entries:
        # key の形式を先に検査し、不正なら書き出す前に拒否する
        _check_key(entry["key"])
        # type は @article などの種類名になるため英字だけに限る
        entry_type = entry["type"]
        if not isinstance(entry_type, str) or not _TYPE_PATTERN.match(entry_type):
            raise ValueError("type は英字だけで指定してください: %r" % (entry_type,))
        # 著者は and で区切って1つの値にする
        authors = entry.get("authors") or []
        lines = ["@%s{%s," % (entry_type, entry["key"])]
        if authors:
            joined = " and ".join(_escape_value(a) for a in authors)
            lines.append("  author = {%s}," % joined)
        lines.append("  title = {%s}," % _escape_value(entry["title"]))
        lines.append("  year = {%s}," % _escape_value(entry["year"]))
        lines.append("}")
        blocks.append("\n".join(lines) + "\n")
    # エントリどうしは空行で区切る
    return "\n".join(blocks)
