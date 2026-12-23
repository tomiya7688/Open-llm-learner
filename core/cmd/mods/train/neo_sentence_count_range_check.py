# 要約の文の数が、最小数と最大数の範囲に入っているかを確かめる純粋な関数。ファイル I/O・ネットワーク・GUI は使わない。標準ライブラリのみ。
# 判断: 文の数は簡単な規則で数える。終端記号（。！？.!?）の直後で区切り、空白だけの区間を除いた数とする。終端記号で終わらない空白でない文字列は 1 文とする
# 判断: 末尾の空白は数えない。小数点の「.」も終端記号として扱う（簡単な規則のため）
# 判断: 数の境界（count が min_count や max_count に等しい時）は範囲に入るとみなす

from __future__ import annotations

import re

# 終端記号の直後で区切る正規表現（区切り文字は前の区間に残す）
_SPLIT_PATTERN = re.compile("(?<=[。！？.!?])")


# {"責務":"文の数を数える",
#  "処理":["末尾の空白を取り除く","終端記号の直後で区切る","空白だけの区間を除き、残りの区間の数を返す"],
#  "引数":{"text":"数える対象の文字列"},
#  "戻り値":{"型":"int","内容":"文の数（0 以上）"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"text が str でない時"},
#  "補足":"終端記号で終わらない空白でない文字列は 1 文とみなす。空文字列と空白だけの文字列は 0 文"}
def _count_sentences(text: str) -> int:
    # 文字列でなければ数えられないので TypeError にする
    if not isinstance(text, str):
        raise TypeError("text は str にしてください: %s" % type(text).__name__)
    # 末尾の空白は数えないので取り除く
    stripped = text.rstrip()
    # 終端記号の直後で区切り、空白だけの区間は文とみなさない
    pieces = _SPLIT_PATTERN.split(stripped)
    return sum(1 for piece in pieces if piece.strip() != "")


# {"責務":"要約の文の数が、最小数と最大数の範囲に入っているかを確かめる",
#  "処理":["min_count と max_count が int（bool を除く）か確かめる","0 <= min_count <= max_count を確かめる","_count_sentences で文の数を数える","count が min_count より少ない時と max_count より多い時を問題として作る"],
#  "引数":{"text":"検査する文字列","min_count":"文の数の下限（0 以上）","max_count":"文の数の上限（min_count 以上）"},
#  "戻り値":{"型":"dict","内容":"ok（問題が無い時 True）、count（文の数）、problems（問題の一行ずつの説明の list）"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":{"TypeError":"text が str でない時、または min_count か max_count が int でない時（bool を含む）","ValueError":"min_count か max_count の範囲が 0 <= min_count <= max_count に合わない時"},
#  "補足":"問題の説明は一行で、空や改行を含まない"}
def neo_sentence_count_range_check(text: str, min_count: int, max_count: int) -> dict:
    # 境界の型を確かめる（bool は int の部分型だが、個数としては受け付けない）
    for name, value in (("min_count", min_count), ("max_count", max_count)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError("%s は int にしてください: %s" % (name, type(value).__name__))
    # 範囲が矛盾していれば ValueError にする
    if not 0 <= min_count <= max_count:
        raise ValueError(
            "範囲が合いません: 0 <= min_count <= max_count が必要です（min_count=%d, max_count=%d）"
            % (min_count, max_count)
        )

    count = _count_sentences(text)

    # 下限・上限の外れを、一行ずつの問題にする
    problems = []
    if count < min_count:
        problems.append("文の数が下限より少ないです: %d < %d" % (count, min_count))
    if count > max_count:
        problems.append("文の数が上限より多いです: %d > %d" % (count, max_count))

    return {"ok": not problems, "count": count, "problems": problems}
