# 判断: 文字種は、空白（space）・数字（digit、10 進数字）・ラテン文字（ASCII と U+00C0〜U+024F の英字）・ひらがな（U+3040〜U+309F）・カタカナ（U+30A0〜U+30FF、U+31F0〜U+31FF、U+FF65〜U+FF9F）・漢字（U+3005、U+3400〜U+4DBF、U+4E00〜U+9FFF）・記号（その他）の 7 種とし、この順で判定する。
# 文字の範囲と文字種名の対応。先頭から順に判定する。
_RANGES = (
    ("hiragana", 0x3040, 0x309F),
    ("katakana", 0x30A0, 0x30FF),
    ("katakana", 0x31F0, 0x31FF),
    ("katakana", 0xFF65, 0xFF9F),
    ("kanji", 0x3005, 0x3005),
    ("kanji", 0x3400, 0x4DBF),
    ("kanji", 0x4E00, 0x9FFF),
)


# {
#   "責務": {"script_run_split": "文字列を文字種が連続する区間の列に分ける"},
#   "処理": [
#     "入力が文字列であることを確かめる",
#     "各文字の文字種を空白・数字・ラテン文字・ひらがな・カタカナ・漢字・記号の順に判定する",
#     "同じ文字種が続く間は一つの区間にまとめる",
#     "区間の列（文字種名と文字列）を返す"
#   ],
#   "引数": {"text": "区間に分ける文字列"},
#   "戻り値": {
#     "runs": "区間の列。各要素は script（文字種名）と text（その区間の文字列）"
#   },
#   "エラー": {"TypeError": "text が文字列でない"},
#   "補足": ["空の文字列は runs が空の列になる"]
# }
def script_run_split(text):
    # 入力が文字列でなければ拒否する
    if not isinstance(text, str):
        raise TypeError("text は文字列である必要があります")

    runs = []
    for ch in text:
        # 一文字ずつ文字種を判定する
        script = _script_of(ch)
        # 直前の区間と文字種が同じなら、その区間に続ける
        if runs and runs[-1]["script"] == script:
            runs[-1]["text"] += ch
        else:
            runs.append({"script": script, "text": ch})
    return {"runs": runs}


# {
#   "責務": {"_script_of": "一文字の文字種名を返す"},
#   "処理": [
#     "空白・数字・ASCII と U+00C0〜U+024F の英字を判定する",
#     "文字の範囲表でひらがな・カタカナ・漢字を判定する",
#     "どれにも当たらなければ記号とする"
#   ],
#   "引数": {"ch": "判定する一文字"},
#   "戻り値": {"script": "文字種名（space・digit・latin・hiragana・katakana・kanji・symbol のいずれか）"},
#   "補足": ["数字は str.isdecimal() で判定する（全角数字を含む）"]
# }
def _script_of(ch):
    # 空白を最初に判定する
    if ch.isspace():
        return "space"
    # 10 進数字（全角を含む）を数字とする
    if ch.isdecimal():
        return "digit"
    # ASCII の英字と、ラテン拡張の英字をラテン文字とする
    code = ord(ch)
    if ch.isalpha() and (code < 0x80 or 0x00C0 <= code <= 0x024F):
        return "latin"
    # 文字の範囲表でかな・漢字を判定する
    for name, low, high in _RANGES:
        if low <= code <= high:
            return name
    # どれにも当たらなければ記号とする
    return "symbol"
