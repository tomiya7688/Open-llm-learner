# 判断: 純粋関数。副作用なし。
# コードブロックの言語名を表示名に変える（U9279）。外部への通信・保存は行わない。

import re

_LANG_MAX_LEN = 32
_LANG_PATTERN = re.compile(r"[A-Za-z0-9+#_-]+")


# {"責務":"コードブロックの言語名を表示名にする","処理":"str か確かめ、空なら「テキスト」を返し、使える形なら言語名をそのまま返す","引数":{"lang":"コードブロックの言語名（str）"},"戻り値":"表示名（str）","エラー":"str でない時は TypeError。32 文字超えや使えない文字の時は ValueError","補足":"表示名の変換表は仕様になく、言語名をそのまま表示名にする"}
def neo_chat_code_copy_label(lang):
    # 型が str でなければ拒否する
    if not isinstance(lang, str):
        raise TypeError("言語名は str で指定してください")
    if lang == "":
        return "テキスト"
    if len(lang) > _LANG_MAX_LEN or _LANG_PATTERN.fullmatch(lang) is None:
        raise ValueError("言語名の範囲外の文字、または長すぎる言語名です")
    return lang
