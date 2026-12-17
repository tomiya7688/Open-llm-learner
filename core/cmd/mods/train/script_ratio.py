#!/usr/bin/env python3
# 文字列の文字種ごとの割合を求める純粋な関数。外部接続・ファイル入出力は行わない。
# 判断: 空白は数えず、残りの文字の総数を分母にする。割合は小数のまま返す（丸めない）。
# 判断: 漢字には々と〇を含め、ラテン文字は Unicode 名が LATIN で始まる英字とする。数字は Unicode の十進数字（Nd）とし、それ以外の空白でない文字は記号とする。
# {"責務":{"module":"文字種（ひらがな・カタカナ・漢字・ラテン文字・数字・記号）の割合を数える"},"補足":["数えられる文字が無い時は全ての割合を 0.0 にする"]}
import unicodedata

# 文字種の名前の並び（戻り値の辞書のキーの順番に使う）
_SCRIPT_NAMES = ("ひらがな", "カタカナ", "漢字", "ラテン文字", "数字", "記号")


# {"責務":{"_script_of":"一文字の文字種の名前を返す"},"処理":["ひらがな・カタカナ・漢字の Unicode 範囲を順に確かめる","英字・十進数字を Unicode の名前と分類で確かめる","どれにも当たらなければ記号とする"],"引数":{"ch":"判定する一文字（空白でないもの）"},"戻り値":{"文字種":"文字種の名前（_SCRIPT_NAMES のいずれか）"},"副作用":{},"エラー":{},"補足":["内部用の関数で、利用者は直接呼ばない"]}
def _script_of(ch):
    # ひらがなの範囲（U+3040 から U+309F）
    if "\u3040" <= ch <= "\u309f":
        return "ひらがな"
    # カタカナの範囲（半角のカタカナ、片仮名拡張を含む）
    if "\u30a0" <= ch <= "\u30ff" or "\u31f0" <= ch <= "\u31ff" or "\uff66" <= ch <= "\uff9f":
        return "カタカナ"
    # 漢字の範囲（統合漢字・拡張 A・互換漢字に加え、々と〇）
    if "\u4e00" <= ch <= "\u9fff" or "\u3400" <= ch <= "\u4dbf" or "\uf900" <= ch <= "\ufaff" or ch in "々〇":
        return "漢字"
    # 英字は Unicode 名が LATIN で始まるものとする
    if ch.isalpha() and unicodedata.name(ch, "").startswith("LATIN"):
        return "ラテン文字"
    # 十進数字（Nd）は数字として数える
    if unicodedata.category(ch) == "Nd":
        return "数字"
    return "記号"


# {"責務":{"script_ratio":"文字列の空白以外の文字を文字種ごとに数え、割合を返す"},"処理":["文字列でない時は ValueError にする","空白の文字は数えずに飛ばす","残りの文字を文字種ごとに件数として数える","件数を総数で割り、文字種の順に割合の辞書を作る"],"引数":{"text":"割合を調べる文字列"},"戻り値":{"ひらがな":"割合（0 から 1 の小数）","カタカナ":"割合","漢字":"割合","ラテン文字":"割合","数字":"割合","記号":"割合"},"副作用":{},"エラー":{"ValueError":"text が文字列でない時"},"補足":["空の文字列や空白だけの文字列は、全ての割合が 0.0 になる","六つの割合の合計は、数えられた文字があれば 1.0 になる"]}
def script_ratio(text):
    # 入力が文字列かを先に確かめる
    if not isinstance(text, str):
        raise ValueError("text は文字列で指定してください")
    # 文字種ごとの件数を、0 で初期化して数える
    counts = {name: 0 for name in _SCRIPT_NAMES}
    total = 0
    for ch in text:
        # 空白は割合の対象にしない
        if ch.isspace():
            continue
        counts[_script_of(ch)] += 1
        total += 1
    # 数えられた文字が無い時は、分母が 0 になるので全て 0.0 にする
    if total == 0:
        return {name: 0.0 for name in _SCRIPT_NAMES}
    return {name: counts[name] / total for name in _SCRIPT_NAMES}
