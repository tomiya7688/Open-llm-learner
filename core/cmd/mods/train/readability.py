#!/usr/bin/env python3
# 文章の読みやすさの指標（U3106）: 文の数・平均と最長の文字数・漢字とカタカナの割合を数える純粋な関数。外部への通信はしない。標準ライブラリのみ。
# {"責務":{"readability_stats":"文章から読みやすさの指標を数える"},
#  "処理":["句点（。．.）で文を分け、空白だけの文は除く","空白を除いた字数で文字数を数える","漢字（U+4E00〜U+9FFF）とカタカナ（U+30A0〜U+30FF）の割合を数える"],
#  "引数":{"text":"文章の文字列"},"戻り値":"指標の辞書",
#  "エラー":"text が文字列でないときは ValueError"}

# 文の区切りとして扱う文字（全角の句点・全角のピリオド・半角のピリオド）
SENTENCE_END_CHARS = ("。", "．", ".")
# 漢字（CJK 統合漢字）の範囲
KANJI_RANGE = (0x4E00, 0x9FFF)
# カタカナの範囲
KATAKANA_RANGE = (0x30A0, 0x30FF)


# {"責務":{"_count_chars":"空白を除いた字数を数える"},
#  "引数":{"s":"数える文字列"},"戻り値":"空白を除いた字数"}
def _count_chars(s):
    # 空白（全角空白や改行を含む）は字数に入れない
    return sum(1 for c in s if not c.isspace())


# {"責務":{"readability_stats":"文章から文の数・平均と最長の文字数・漢字とカタカナの割合を数える"},
#  "処理":["文章が文字列か確かめる","全字数（空白を除く）を数える","句点の位置で文に分け、空白だけの文は数えない","漢字とカタカナの字数を数える","割合と平均を丸めて辞書にする"],
#  "引数":{"text":"文章の文字列"},
#  "戻り値":{"sentences":"文の数（int）","avg_chars":"文の平均の字数（小数第一位に丸めた float）","max_chars":"最長の文の字数（int）","kanji_ratio":"漢字の割合（0 から 1、小数第二位に丸めた float）","katakana_ratio":"カタカナの割合（0 から 1、小数第二位に丸めた float）"},
#  "エラー":"text が文字列でないときは ValueError",
#  "補足":"割合の分母は空白を除いた全字数（句点を含む）。全字数が 0 のときは全部 0 にする。文の字数は句点を除いた字数"}
def readability_stats(text):
    if not isinstance(text, str):
        raise ValueError("text は文字列で指定してください")

    # 空白を除いた全字数と、漢字・カタカナの字数を一度に数える
    total = 0
    kanji = 0
    katakana = 0
    for c in text:
        if c.isspace():
            continue
        total += 1
        cp = ord(c)
        if KANJI_RANGE[0] <= cp <= KANJI_RANGE[1]:
            kanji += 1
        elif KATAKANA_RANGE[0] <= cp <= KATAKANA_RANGE[1]:
            katakana += 1

    # 全角と半角の区切りを同じ句点にそろえ、文ごとの字数を集める
    normalized = text
    for mark in SENTENCE_END_CHARS[1:]:
        normalized = normalized.replace(mark, "。")
    lengths = []
    for segment in normalized.split("。"):
        n = _count_chars(segment)
        # 空白だけの文は数えない
        if n > 0:
            lengths.append(n)

    if total == 0:
        return {
            "sentences": 0,
            "avg_chars": 0.0,
            "max_chars": 0,
            "kanji_ratio": 0.0,
            "katakana_ratio": 0.0,
        }

    avg = round(sum(lengths) / len(lengths), 1) if lengths else 0.0
    return {
        "sentences": len(lengths),
        "avg_chars": avg,
        "max_chars": max(lengths) if lengths else 0,
        "kanji_ratio": round(kanji / total, 2),
        "katakana_ratio": round(katakana / total, 2),
    }
