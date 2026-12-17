#!/usr/bin/env python3
# 言語に応じて 1 行コメントを除去する純粋な関数（コードの学習前の整形）。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 対応する言語は python（#）、javascript（//）、c（//）の 3 種とし、それ以外は ValueError にする
# 判断: 引用符（' " と javascript の `）の中のコメント記号は無視し、引用符は同じ行の中で閉じるものだけ読み飛ばす（閉じないものは普通の文字）
# 判断: ブロックコメント（/* */）と Python の三連引用符は対象外とする

# 言語ごとのコメント記号と引用符
_MARKERS = {"python": "#", "javascript": "//", "c": "//"}
_QUOTES = {"python": "'\"", "javascript": "'\"`", "c": "'\""}


# {"責務":{"_find_quote_end":"開始の引用符に対応する閉じ引用符の位置を、同じ行の中で探す"},
#  "引数":{"line":"検査する 1 行の文字列","start":"開始の引用符の位置"},
#  "戻り値":"閉じ引用符の位置（無ければ None）"}
def _find_quote_end(line, start):
    quote = line[start]
    n = len(line)
    j = start + 1
    while j < n:
        # バックスラッシュは次の 1 文字をエスケープとして読み飛ばす
        if line[j] == "\\":
            j += 2
            continue
        if line[j] == quote:
            return j
        j += 1
    return None


# {"責務":{"_strip_line":"1 行からコメントを取り除き、取り除いたかを返す"},
#  "処理":["先頭から読み、引用符は同じ行で閉じるものだけ読み飛ばす","コメント記号に当たったら、そこから後ろを切り捨てる","切り捨てた前の部分の末尾の空白を取り除く"],
#  "引数":{"line":"処理する 1 行","marker":"コメント記号","quotes":"引用符の文字列"},
#  "戻り値":{"line":"コメントを除いた行","removed":"コメントを取り除いたかの真偽値"}}
def _strip_line(line, marker, quotes):
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        # 引用符の中のコメント記号は無視する
        if ch in quotes:
            end = _find_quote_end(line, i)
            if end is not None:
                i = end + 1
                continue
            i += 1
            continue
        # コメント記号に当たったら、そこから行末までを除く
        if line.startswith(marker, i):
            return line[:i].rstrip(" \t"), True
        i += 1
    return line, False


# {"責務":{"code_comment_strip":"言語に応じた 1 行コメントを除去し、除去した行数を返す"},
#  "処理":["文字列か、言語名が文字列か確かめる","空の文字列と未対応の言語名をエラーにする","改行で行に分け、各行からコメントを取り除く","取り除いた行数を数え、改行で結び直す"],
#  "引数":{"text":"処理するコードの文字列","language":"言語名（python・javascript・c のいずれか）"},
#  "戻り値":{"text":"コメントを除いたコードの文字列","removed":"コメントを取り除いた行数"},
#  "エラー":{"TypeError":"text または language が文字列でないとき","ValueError":"text が空の文字列のとき、または language が未対応のとき"},
#  "補足":["行の数は変えない（コメントだけの行は空の行になる）"]}
def code_comment_strip(text, language):
    if not isinstance(text, str):
        raise TypeError("text は文字列で指定してください")
    if not isinstance(language, str):
        raise TypeError("language は文字列で指定してください")
    if text == "":
        raise ValueError("text は空の文字列にできません")
    if language not in _MARKERS:
        raise ValueError("未対応の言語です: " + language)

    marker = _MARKERS[language]
    quotes = _QUOTES[language]
    out_lines = []
    removed = 0
    for line in text.split("\n"):
        new_line, changed = _strip_line(line, marker, quotes)
        out_lines.append(new_line)
        if changed:
            removed += 1
    return {"text": "\n".join(out_lines), "removed": removed}
