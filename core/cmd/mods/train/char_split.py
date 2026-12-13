# 文字単位の取り込み（U1310）。分かち書きの無い文章を、1文字（コードポイント）ごとに分ける。
# {"責務":{"module":"文字列を1文字ずつに分け、連結すると元に戻ることと、文字の種類と回数の一覧を返す"},
#  "副作用":{"ファイル":"なし"},"エラー":{"TypeError":"文字列以外を渡した時"}}
from collections import Counter


# 文字列を1文字（コードポイント）ごとの列にする。未知の文字や絵文字も、そのまま1要素として残す。
# {"責務":{"split_chars":"文字列を1文字ずつの列にする。連結すると元の文字列に戻る"},
#  "処理":["str の反復で、コードポイントごとに1要素にする","空文字列は空の列にする"],
#  "引数":{"text":"分ける文字列（str）"},"戻り値":{"chars":"1文字ずつの文字列の列（list of str）"},
#  "副作用":{"ファイル":"なし"},"エラー":{"TypeError":"text が str でない時"}}
def split_chars(text):
    if not isinstance(text, str):
        raise TypeError("text は str にしてください")
    # 1文字ずつ取り出す。結合文字や絵文字の並びも、コードポイントごとに分けて失わない
    return list(text)


# 1文字ずつの列を連結して、元の文字列に戻す。
# {"責務":{"join_chars":"split_chars で得た列を連結し、元の文字列にする"},
#  "処理":["文字列の列を空文字列に連結する"],
#  "引数":{"chars":"1文字ずつの文字列の列（list of str）"},"戻り値":{"text":"連結した文字列（str）"},
#  "副作用":{"ファイル":"なし"},"エラー":{"TypeError":"要素が str でない時"}}
def join_chars(chars):
    for c in chars:
        if not isinstance(c, str):
            raise TypeError("要素は str にしてください")
    return "".join(chars)


# 文章に出現した文字の種類と回数を、回数の多い順に返す。同じ回数は、先に出た文字を前にする。
# {"責務":{"char_inventory":"文章に出た文字と回数を、回数の多い順の一覧にする"},
#  "処理":["split_chars で1文字ずつに分ける","出現回数を数え、回数の降順に並べる（同数は初出順）"],
#  "引数":{"text":"数える文字列（str）"},"戻り値":{"inventory":"(文字, 回数) の列（list of tuple）"},
#  "副作用":{"ファイル":"なし"},"エラー":{"TypeError":"text が str でない時"}}
def char_inventory(text):
    # Counter.most_common は同数のとき挿入順（初出順）を保つ
    counts = Counter(split_chars(text))
    return counts.most_common()
