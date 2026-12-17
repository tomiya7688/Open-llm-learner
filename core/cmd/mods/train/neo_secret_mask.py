# 文字列の中の秘密らしき値を "***" に置き換える純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: "hf_" と "sk-" は、直後の英数字が 8 文字以上続く部分を置き換える（英数字の並びの途中で止まる）
# 判断: "Bearer " は、その後の空白以外の文字列だけを置き換え、"Bearer " の文字は残す（例: "Bearer ***"）
# 判断: 大文字と小文字は区別する（"HF_" や "bearer " は置き換えない）
# 判断: 語の途中に現れても置き換える（語の境界は見ない）

from __future__ import annotations

import re


# 置き換えの対象パターン。hf_ と sk- は英数字 8 文字以上、Bearer は後ろの空白以外の文字列
_TOKEN_PATTERN = re.compile(r"hf_[A-Za-z0-9]{8,}|sk-[A-Za-z0-9]{8,}")
_BEARER_PATTERN = re.compile(r"(Bearer )\S+")
_MASK = "***"


# {"責務":{"mask":"文字列中の秘密らしき値を *** に置き換えた文字列を返す"},
#  "処理":["text が str か確かめ、違えば TypeError にする","空文字列ならそのまま空文字列を返す","hf_ と sk- の英数字 8 文字以上の並びを *** に置き換える","Bearer の後ろの空白以外の文字列を *** に置き換える"],
#  "引数":{"text":"置き換えを行う元の文字列"},
#  "戻り値":{"masked":"秘密らしき値を *** に置き換えた文字列"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"text が str でない時"},
#  "補足":["置き換えるものが無ければ、入力と同じ内容の文字列を返す"]}
def mask(text: str) -> str:
    # 型を確かめる（str 以外は TypeError）
    if not isinstance(text, str):
        raise TypeError("text は文字列で指定してください")
    # 空文字列はそのまま返す
    if text == "":
        return ""

    # hf_ と sk- で始まる英数字の並びを置き換える
    masked = _TOKEN_PATTERN.sub(_MASK, text)
    # Bearer の後ろの値を置き換える（"Bearer " の部分は残す）
    masked = _BEARER_PATTERN.sub(lambda m: m.group(1) + _MASK, masked)
    return masked
