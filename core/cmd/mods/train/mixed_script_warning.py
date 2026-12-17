# 判断: 日本語の文字（ひらがな・カタカナ・漢字）とラテン文字の2系統で数え、両方が文字全体の20%以上（5で割った以上）の時だけ混在の警告にする。
# 数字・記号・空白は数えない。

# 系統の判定に使う、日本語の文字の範囲（ひらがな・カタカナ・半角カタカナ・漢字）
_JA_RANGES = (
    (0x3040, 0x30FF),
    (0x31F0, 0x31FF),
    (0x3400, 0x4DBF),
    (0x4E00, 0x9FFF),
    (0xFF66, 0xFF9D),
)
# ラテン文字として数える最大のコードポイント（基本ラテン文字と拡張ラテン文字 A・B まで）
_LATIN_MAX = 0x024F


# {
#   "責務": { "_family": "1字の文字を日本語（ja）・ラテン文字（latin）・対象外（None）に分ける" },
#   "処理": [
#     "日本語の範囲に入るか調べる",
#     "ラテン文字の範囲で文字であるか調べる",
#     "どちらでもなければ None を返す"
#   ],
#   "引数": { "ch": "1字の文字列" },
#   "戻り値": { "result": "ja・latin・None のいずれか" },
#   "補足": ["数字・記号・空白は None になる"]
# }
def _family(ch):
    code = ord(ch)
    # 日本語の範囲に入るなら ja
    for low, high in _JA_RANGES:
        if low <= code <= high:
            return "ja"
    # ラテン文字の範囲で文字なら latin（数字は isalpha で外れる）
    if code <= _LATIN_MAX and ch.isalpha():
        return "latin"
    return None


# {
#   "責務": { "mixed_script_warning": "文字の系統（日本語・ラテン文字）が混在しているかを判定し、警告の有無と理由を返す" },
#   "処理": [
#     "入力が文字列か検査する",
#     "1字ずつ系統を判定して数える",
#     "文字が1つもなければ empty を返す",
#     "両方の系統が全体の20%以上なら mixed の警告を出す",
#     "そうでなければ single を返す"
#   ],
#   "引数": { "text": "判定する文字列" },
#   "戻り値": { "result": "{ \"warning\": 真偽値, \"verdict\": 判定名, \"reason\": 理由, \"families\": { \"ja\": 件数, \"latin\": 件数 } } の辞書" },
#   "エラー": { "TypeError": "text が文字列でない" },
#   "補足": ["判定名は empty・single・mixed の3つ", "ラテン文字が1字だけの少数は警告しない"]
# }
def mixed_script_warning(text):
    # 型の検査
    if not isinstance(text, str):
        raise TypeError("text は文字列である必要があります")
    counts = {"ja": 0, "latin": 0}
    for ch in text:
        family = _family(ch)
        if family is not None:
            counts[family] += 1
    total = counts["ja"] + counts["latin"]
    # 数える文字がなければ警告の判断はできない
    if total == 0:
        return {"warning": False, "verdict": "empty", "reason": "数える文字がありません", "families": counts}
    # 割合は整数で比べる（件数 × 5 が全体以上なら20%以上）
    qualified = [name for name in ("ja", "latin") if counts[name] * 5 >= total]
    if len(qualified) == 2:
        return {
            "warning": True,
            "verdict": "mixed",
            "reason": "日本語の文字とラテン文字が混在しています",
            "families": counts,
        }
    return {
        "warning": False,
        "verdict": "single",
        "reason": "主な系統は1つで、少数の文字は警告しません",
        "families": counts,
    }
