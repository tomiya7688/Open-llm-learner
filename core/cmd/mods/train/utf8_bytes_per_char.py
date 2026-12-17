# 判断: 文字種の分類は detect_language_family の classify_char と同じ境界を使う。
# 判断: 空白は平均の対象に入れない。空白は 1 バイトで、言語ごとの量の見積もりを偏らせるため。
# 判断: 平均は小数のまま返し、丸めは呼び出し側に任せる。
# 判断: 対象の文字が無い時は、文字種ごとの平均と全体の平均をどちらも空・0.0 で返す。

from detect_language_family import classify_char

# {
#   "責務": {"utf8_bytes_per_char": "文字種ごとに、UTF-8 で 1 文字あたりの平均バイト数を求める"},
#   "処理": ["型を検査する", "空白以外の文字を一つずつ分類する", "文字種ごとのバイト数と文字数を足す", "文字種ごとの平均と全体の平均を求める"],
#   "引数": {"text": "見積もる文字列"},
#   "戻り値": {
#     "avg_bytes": "文字種名から平均バイト数への辞書（件数が 1 以上の文字種だけ）",
#     "counts": "文字種名から文字数への辞書（件数が 1 以上の文字種だけ）",
#     "overall": "全体の平均バイト数（対象が無い時は 0.0）"
#   },
#   "エラー": {"TypeError": "text が文字列でない"},
#   "補足": ["文字種は classify_char の名前（hiragana・katakana・kanji・latin・digit・symbol・other）"]
# }
def utf8_bytes_per_char(text):
    # 文字列以外は見積もれないので拒否する
    if not isinstance(text, str):
        raise TypeError("text は文字列である必要があります")
    byte_totals = {}
    char_counts = {}
    for ch in text:
        name = classify_char(ch)
        # 空白は対象外
        if name is None:
            continue
        # UTF-8 でのバイト数を文字種ごとに足す
        byte_totals[name] = byte_totals.get(name, 0) + len(ch.encode("utf-8"))
        char_counts[name] = char_counts.get(name, 0) + 1
    avg_bytes = {name: byte_totals[name] / char_counts[name] for name in char_counts}
    all_chars = sum(char_counts.values())
    # 対象が無い時は全体の平均を 0.0 にする
    overall = sum(byte_totals.values()) / all_chars if all_chars else 0.0
    return {"avg_bytes": avg_bytes, "counts": dict(char_counts), "overall": overall}
