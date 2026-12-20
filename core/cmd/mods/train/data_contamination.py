# 学習データの重複（汚染）を、空白と大文字小文字を正規化して検出する（Issue #145）。
# 外部への通信・ファイルの読み書きは行わない純粋な関数だけを置く。
# {"責務":{"module":"学習データの文字列から正規化後に同じ内容になる組を見つける"},
#  "処理":["_normalize: NFKC・空白の整理・小文字化を行う","find_duplicates: 正規化後の内容ごとに元の位置を集め、2 件以上の組だけ返す"],
#  "補足":"正規化は表記ゆれの吸収のみを行い、意味の違いは判定しない。"}
import re
import unicodedata

# 連続する空白（半角・全角スペースやタブ・改行など）を 1 つの半角スペースにするための正規表現
_WHITESPACE_RUN = re.compile(r"\s+")


# {"責務":{"_normalize":"文字列を比較用の形に正規化する"},
#  "処理":["NFKC で互換文字を標準形にする","連続する空白を 1 つの半角スペースにする","前後の空白を除去する","小文字にする"],
#  "引数":{"text":"正規化する文字列"},
#  "戻り値":{"str":"正規化後の文字列"},
#  "副作用":"なし",
#  "エラー":"text が文字列でない時は TypeError"}
def _normalize(text):
    # 文字列でない値は、暗黙の変換をせずに拒否する
    if not isinstance(text, str):
        raise TypeError("texts の要素は文字列でなければなりません")
    # NFKC で全角英数や互換文字をそろえてから空白を整える
    folded = unicodedata.normalize("NFKC", text)
    return _WHITESPACE_RUN.sub(" ", folded).strip().lower()


# {"責務":{"find_duplicates":"正規化後に同じ内容になる文字列の組を、元の位置の列として返す"},
#  "処理":["各要素を正規化し、内容ごとに元の位置（index）を集める","位置が 2 つ以上ある内容だけを組として残す","組は先頭の位置の昇順、組の中も昇順にそろえる"],
#  "引数":{"texts":"検査する文字列の列（反復可能）"},
#  "戻り値":{"list[list[int]]":"重複した位置の組の列。重複が無ければ空の列"},
#  "副作用":"なし",
#  "エラー":"texts の要素に文字列でないものがあれば TypeError"}
def find_duplicates(texts):
    # 正規化後の内容ごとに、出現した元の位置を順に集める
    groups = {}
    for index, text in enumerate(texts):
        groups.setdefault(_normalize(text), []).append(index)
    # 2 件以上ある組だけを重複として残し、先頭の位置の順に並べる
    duplicates = [positions for positions in groups.values() if len(positions) >= 2]
    duplicates.sort(key=lambda positions: positions[0])
    return duplicates
