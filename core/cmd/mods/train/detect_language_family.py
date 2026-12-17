# 判断: 数える対象は空白以外の文字とし、割合の分母は空白以外の文字の総数とする。
# 判断: 記号の割合が 0.3 以上なら code とする（設計書 4 節の「記号の割合が高い時」の具体値）。
# 判断: 仮名と漢字の割合の和 jp と、英字の割合 en が共に 0.2 以上なら mixed とする。
# 判断: mixed に当たらず jp が 0.3 以上かつ jp > en なら ja、en が 0.3 以上かつ en > jp なら en とする。
# 判断: 上記のどれにも当たらない時と、空文字・空白だけの入力は other とする。
# 判断: 文字種の境界は、ひらがな U+3040-309F、カタカナ U+30A0-30FF と半角 U+FF65-FF9F、漢字 U+4E00-9FFF・U+3400-4DBF・々、英字は U+024F 以下の字母、10 進数字とする。

# 文字種の名前の順番（割合の辞書の並び順にも使う）
SCRIPT_KEYS = ("hiragana", "katakana", "kanji", "latin", "digit", "symbol", "other")

# 判定名ごとの表示文言
FAMILY_LABELS = {
    "ja": "日本語",
    "en": "英語",
    "mixed": "混在",
    "code": "コード",
    "other": "その他",
}

# {
#   "責務": {"classify_char": "1 文字を文字種の名前に分類する。空白は対象外として None を返す"},
#   "処理": ["空白なら None を返す", "コードポイントの範囲で仮名・漢字を判定する", "字母と 10 進数字を判定する", "それ以外は記号とする"],
#   "引数": {"ch": "長さ 1 の文字列"},
#   "戻り値": {"name": "文字種の名前（SCRIPT_KEYS の一つ）。空白なら None"},
#   "補足": ["仮名は、ひらがな・カタカナ・半角カナを含む", "字母のうち U+024F 以下は latin、それ以外は other"]
# }
def classify_char(ch):
    # 空白は文字種の割合に数えない
    if ch.isspace():
        return None
    cp = ord(ch)
    # ひらがなの範囲
    if 0x3040 <= cp <= 0x309F:
        return "hiragana"
    # カタカナと半角カナの範囲
    if 0x30A0 <= cp <= 0x30FF or 0xFF65 <= cp <= 0xFF9F:
        return "katakana"
    # 漢字と、漢字と同じ扱いの々
    if 0x4E00 <= cp <= 0x9FFF or 0x3400 <= cp <= 0x4DBF or cp == 0x3005:
        return "kanji"
    if ch.isalpha():
        # 英字（ラテン文字）の範囲だけを latin とし、他の文字体系は other とする
        if cp <= 0x024F:
            return "latin"
        return "other"
    if ch.isdecimal():
        return "digit"
    # 字母・数字以外（句読点・括弧・演算子など）は記号とする
    return "symbol"

# {
#   "責務": {"count_scripts": "文字列の文字種ごとの文字数を数える"},
#   "処理": ["文字を一つずつ分類する", "空白は飛ばす", "文字種ごとに件数を足す"],
#   "引数": {"text": "数える文字列"},
#   "戻り値": {"counts": "SCRIPT_KEYS の全てをキーに持つ件数の辞書"},
#   "補足": ["件数は空白を除いた文字の数"]
# }
def count_scripts(text):
    # 全ての文字種を 0 で初期化する
    counts = {key: 0 for key in SCRIPT_KEYS}
    for ch in text:
        name = classify_char(ch)
        if name is None:
            continue
        counts[name] += 1
    return counts

# {
#   "責務": {"detect_language_family": "文字種の割合から言語の大まかな判定を返す"},
#   "処理": ["型を検査する", "文字種ごとの件数と割合を求める", "記号の割合で code を判定する", "仮名漢字とラテン文字の割合で mixed・ja・en を判定する", "どれにも当たらなければ other を返す"],
#   "引数": {"text": "判定する文字列"},
#   "戻り値": {
#     "family": "判定名（ja・en・mixed・code・other のいずれか）",
#     "label": "判定名の表示文言",
#     "ratios": "文字種ごとの割合の辞書（SCRIPT_KEYS の全てをキーに持つ。合計は 1.0。空入力は全て 0.0）"
#   },
#   "エラー": {"TypeError": "text が文字列でない"},
#   "補足": ["判定の具体値は、モジュール先頭の判断の行に書く"]
# }
def detect_language_family(text):
    # 文字列以外は判定できないので拒否する
    if not isinstance(text, str):
        raise TypeError("text は文字列である必要があります")
    counts = count_scripts(text)
    total = sum(counts.values())
    # 空白だけ、または空の入力は判定しない
    if total == 0:
        return {
            "family": "other",
            "label": FAMILY_LABELS["other"],
            "ratios": {key: 0.0 for key in SCRIPT_KEYS},
        }
    ratios = {key: counts[key] / total for key in SCRIPT_KEYS}
    # 仮名と漢字をまとめた日本語側の割合
    jp = ratios["hiragana"] + ratios["katakana"] + ratios["kanji"]
    # 英字の割合
    en = ratios["latin"]
    # 記号の割合が高いものはコードとして扱う
    if ratios["symbol"] >= 0.3:
        family = "code"
    elif jp >= 0.2 and en >= 0.2:
        family = "mixed"
    elif jp >= 0.3 and jp > en:
        family = "ja"
    elif en >= 0.3 and en > jp:
        family = "en"
    else:
        family = "other"
    return {"family": family, "label": FAMILY_LABELS[family], "ratios": ratios}
