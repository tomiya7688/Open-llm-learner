#!/usr/bin/env python3
# 文字列に含まれる文字を Unicode の範囲（ブロック名の近似）ごとに数える純粋な関数（言語特化の学習の準備）。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 範囲はブロック名の近似とし、ASCII・ラテン拡張・ギリシャ/キリル・ひらがな・カタカナ・CJK 記号・CJK 統合漢字・CJK 拡張A・ハングル・全角/半角・その他 の順に判定する
# 判断: 件数が 0 の範囲は表に含めず、表の順は範囲の定義順に揃える

# 範囲の定義（名前、開始のコードポイント、終了のコードポイント。両端を含む）。先に書いたものを優先する。
_RANGES = [
    ("ASCII", 0x0000, 0x007F),
    ("ラテン拡張", 0x0080, 0x024F),
    ("ギリシャ・キリル", 0x0370, 0x04FF),
    ("CJK 記号と句読点", 0x3000, 0x303F),
    ("ひらがな", 0x3040, 0x309F),
    ("カタカナ", 0x30A0, 0x30FF),
    ("CJK 拡張A", 0x3400, 0x4DBF),
    ("CJK 統合漢字", 0x4E00, 0x9FFF),
    ("ハングル", 0xAC00, 0xD7AF),
    ("全角・半角形", 0xFF00, 0xFFEF),
]
_OTHER = "その他"


# {"責務":{"_range_name":"1 文字のコードポイントが属する範囲の名前を返す"},
#  "引数":{"cp":"コードポイントの整数値"},
#  "戻り値":"範囲の名前（どの範囲にも無ければ「その他」）"}
def _range_name(cp):
    # 定義の順に読み、最初に当たった範囲の名前を返す
    for name, start, end in _RANGES:
        if start <= cp <= end:
            return name
    return _OTHER


# {"責務":{"script_codepoint_range_table":"文字列の文字を Unicode の範囲ごとに数える"},
#  "処理":["文字列か確かめる","空の文字列はエラーにする","先頭から 1 文字ずつ範囲名を求めて件数を増やす","件数が 1 以上の範囲だけを定義の順に並べて返す"],
#  "引数":{"text":"数える文字列"},
#  "戻り値":{"ranges":"範囲名をキー、件数を値とする辞書"},
#  "エラー":{"TypeError":"text が文字列でないとき","ValueError":"text が空の文字列のとき"},
#  "補足":["空白や記号も文字として数える","範囲はブロック名の近似であり、厳密な Script 属性ではない"]}
def script_codepoint_range_table(text):
    if not isinstance(text, str):
        raise TypeError("text は文字列で指定してください")
    if text == "":
        raise ValueError("text は空の文字列にできません")

    # 範囲名ごとの件数を数える
    counts = {}
    for ch in text:
        name = _range_name(ord(ch))
        counts[name] = counts.get(name, 0) + 1

    # 件数の無い範囲は含めず、定義の順（その他は最後）に並べ直す
    order = [name for name, _, _ in _RANGES] + [_OTHER]
    ranges = {name: counts[name] for name in order if name in counts}
    return {"ranges": ranges}
