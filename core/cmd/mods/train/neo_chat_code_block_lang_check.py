# 判断: 純粋関数。副作用なし。
# コードブロックの言語名が空でなく、32 文字以下で英数字・+・#・-・_ だけかを検査する（U9278）。外部への通信・保存は行わない。

import re

_LANG_MAX_LEN = 32
_LANG_PATTERN = re.compile(r"[A-Za-z0-9+#_-]+")


# {"責務":"コードブロックの言語名が使える形かを検査する","処理":"str か確かめ、空・32 文字超え・使えない文字があれば problems に入れる","引数":{"lang":"コードブロックの言語名（str）"},"戻り値":"ok（bool）と problems（list）を持つ dict","エラー":"str でない時は TypeError","補足":"使える文字は ASCII の英数字と + # - _ だけ"}
def neo_chat_code_block_lang_check(lang):
    # 型が str でなければ拒否する
    if not isinstance(lang, str):
        raise TypeError("言語名は str で指定してください")
    problems = []
    if lang == "":
        problems.append("言語名が空です")
    elif len(lang) > _LANG_MAX_LEN:
        problems.append("言語名は 32 文字以下で指定してください")
    elif _LANG_PATTERN.fullmatch(lang) is None:
        problems.append("言語名に使えない文字があります")
    return {"ok": not problems, "problems": problems}
