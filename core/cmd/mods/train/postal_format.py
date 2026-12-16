#!/usr/bin/env python3
# 郵便番号の文字列を「123-4567」の形に整える純粋な関数。外部接続はしない。
import re

# 区切りとして取り除く文字（ハイフンと空白）
_SEPARATOR_RE = re.compile(r"[\s\-]")
# ASCII の数字七桁だけからなる形
_DIGITS7_RE = re.compile(r"[0-9]{7}")


def format_postal(text):
    # {"責務":{"format_postal":"郵便番号を数字七桁に正規化し、123-4567 の形で返す"},"処理":["文字列型か確かめる","ハイフンと空白を取り除く","数字七桁か確かめる","先頭三桁と残り四桁の間にハイフンを入れて返す"],"引数":{"text":"郵便番号の文字列（ハイフンや空白を含んでもよい）"},"戻り値":{"postal":"123-4567 の形の文字列"},"エラー":{"ValueError":"文字列でない・数字七桁でない"},"副作用":{},"補足":["全角の数字は数字として扱わない","入力の文字列は変更しない"]}
    # 文字列でなければ受け付けない
    if not isinstance(text, str):
        raise ValueError("郵便番号は文字列で指定してください: %r" % (text,))
    # 区切りを取り除いた数字の並びを作る
    digits = _SEPARATOR_RE.sub("", text)
    # 数字七桁の形でなければ例外にする
    if not _DIGITS7_RE.fullmatch(digits):
        raise ValueError("郵便番号は数字七桁で指定してください: %r" % (text,))
    # 先頭三桁と残りの四桁の間にハイフンを入れる
    return digits[:3] + "-" + digits[3:]
