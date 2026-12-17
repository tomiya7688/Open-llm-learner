#!/usr/bin/env python3
# 文字列の文字種（ラテン文字・ひらがな・カタカナ・漢字・その他）の数を数え、最多の文字種を返す純粋な関数（構造化言語の学習前検査）。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: ラテン文字は ASCII の英字と Latin-1 補助・拡張 A/B（U+00C0〜U+024F、ただし × ÷ を除く）とする
# 判断: ひらがなは U+3041〜U+309F、カタカナは U+30A1〜U+30FF（中点 U+30FB を除く）と半角カタカナ U+FF66〜U+FF9D とする
# 判断: 漢字は CJK 統合漢字（U+4E00〜U+9FFF）、拡張 A（U+3400〜U+4DBF）と「々」（U+3005）とする
# 判断: 空白（改行や全角空白を含む）は数えない。数字や記号は「その他」に数える
# 判断: 最多が同数のときは固定の順（ラテン文字・ひらがな・カタカナ・漢字・その他）で先のものを返す

# 文字種の名前の固定の順（同数のときの優先順にも使う）
_CATEGORY_ORDER = ("ラテン文字", "ひらがな", "カタカナ", "漢字", "その他")


# {"責務":{"_category":"1 文字の文字種の名前を Unicode の範囲で決める"},
#  "引数":{"ch":"判定する 1 文字（空白ではない）"},
#  "戻り値":"文字種の名前（_CATEGORY_ORDER のいずれか）"}
def _category(ch):
    cp = ord(ch)
    # ASCII の英字と Latin-1 補助・拡張 A/B の文字（× ÷ は除く）
    if ("A" <= ch <= "Z") or ("a" <= ch <= "z"):
        return "ラテン文字"
    if 0xC0 <= cp <= 0x24F and cp not in (0xD7, 0xF7):
        return "ラテン文字"
    if 0x3041 <= cp <= 0x309F:
        return "ひらがな"
    if (0x30A1 <= cp <= 0x30FF and cp != 0x30FB) or 0xFF66 <= cp <= 0xFF9D:
        return "カタカナ"
    if 0x4E00 <= cp <= 0x9FFF or 0x3400 <= cp <= 0x4DBF or cp == 0x3005:
        return "漢字"
    return "その他"


# {"責務":{"text_script_summary":"文字列の文字種ごとの数を数え、最多の文字種を決める"},
#  "処理":["文字列か、空でないかを確かめる","空白以外の文字を 1 文字ずつ文字種に分類して数える","固定の順に最多の文字種を選ぶ（同数は先のもの）"],
#  "引数":{"text":"検査する文字列"},
#  "戻り値":{"dominant":"最多の文字種の名前（空白以外の文字が無ければ None）","counts":"文字種の名前から数への辞書（固定の順）"},
#  "副作用":"なし",
#  "エラー":["text が文字列でないときは TypeError","text が空文字列のときは ValueError"],
#  "補足":["数字や記号は「その他」に数える","空白だけの文字列は dominant を None とする"]}
def text_script_summary(text):
    if not isinstance(text, str):
        raise TypeError("text は文字列で指定してください")
    if text == "":
        raise ValueError("text は空にできません")

    counts = {name: 0 for name in _CATEGORY_ORDER}
    for ch in text:
        # 空白は数えない
        if ch.isspace():
            continue
        counts[_category(ch)] += 1

    # 固定の順に見て、厳密に多いものだけで更新する（同数は先のものが残る）
    dominant = None
    best = 0
    for name in _CATEGORY_ORDER:
        if counts[name] > best:
            best = counts[name]
            dominant = name

    return {"dominant": dominant, "counts": counts}
