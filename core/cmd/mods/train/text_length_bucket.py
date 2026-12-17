#!/usr/bin/env python3
# 文字列の文字数で短・中・長に区分する純粋な関数（学習データの長さの確認）。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 区分の境界は short が 100 文字未満、medium が 100 以上 1000 未満、long が 1000 以上とする
# 判断: 文字数は Python の len（コードポイント数）で数える

# 区分の境界。文字数が _MEDIUM_MIN 未満なら short、_LONG_MIN 未満なら medium、それ以上なら long とする
_MEDIUM_MIN = 100
_LONG_MIN = 1000


# {"責務":{"text_length_bucket":"文字列の文字数から short・medium・long のどれかを決める"},
#  "処理":["文字列か確かめる","空の文字列はエラーにする","文字数を数える","境界の値と比べて区分名を決める"],
#  "引数":{"text":"区分する文字列"},
#  "戻り値":{"bucket":"区分名（short・medium・long のいずれか）","chars":"文字数"},
#  "エラー":{"TypeError":"text が文字列でないとき","ValueError":"text が空の文字列のとき"},
#  "補足":["文字数が 100 は medium、1000 は long に入る"]}
def text_length_bucket(text):
    if not isinstance(text, str):
        raise TypeError("text は文字列で指定してください")
    if text == "":
        raise ValueError("text は空の文字列にできません")

    chars = len(text)
    if chars < _MEDIUM_MIN:
        bucket = "short"
    elif chars < _LONG_MIN:
        bucket = "medium"
    else:
        bucket = "long"
    return {"bucket": bucket, "chars": chars}
