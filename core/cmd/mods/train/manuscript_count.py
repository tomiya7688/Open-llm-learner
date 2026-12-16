# 原稿用紙の字数（U4217）。本文の字数を数え、一行の字数と一枚の行数から行数と枚数を出す。
# 改行（\n）で段落を分け、各段落は一行の字数で折り返す。空の段落も一行として数える。
# 段落の字下げなどの組版の決まりは持たない（推測で字数を足さない）。\r は受け付けない。
# {"責務":{"module":"原稿の字数・行数・枚数を数える"},
#  "処理":["_check_text: 本文が文字列で \\r を含まないか検査する","_check_positive: 一行の字数と一枚の行数が正の整数か検査する","manuscript_pages: 段落ごとに行数を数え、字数と枚数を返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import math


# {"責務":{"_check_text":"本文が文字列で、改行を \\n に限るかを検査する"},
#  "処理":["文字列かを確かめる","\\r が含まれないか確かめる"],
#  "引数":{"text":"検査する本文"},
#  "戻り値":"検査済みの本文（そのまま返す）",
#  "エラー":{"ValueError":"文字列でない・\\r を含む場合"}}
def _check_text(text):
    if not isinstance(text, str):
        raise ValueError("本文は文字列で指定してください")
    # 改行コードは \n に限る。\r が混じると字数の数え方が変わるので拒否する
    if "\r" in text:
        raise ValueError("本文の改行は \\n で指定してください（\\r は使えません）")
    return text


# {"責務":{"_check_positive":"一行の字数・一枚の行数が正の整数かを検査する"},
#  "処理":["bool を拒否する","int 以外を拒否する","1 未満を拒否する"],
#  "引数":{"value":"検査する値","name":"エラー文に出す項目名"},
#  "戻り値":"検査済みの値（int）",
#  "エラー":{"ValueError":"整数でない・bool・1 未満の場合"}}
def _check_positive(value, name):
    # bool は int の一種だが、字数や行数としては意味がないので拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください")
    if value < 1:
        raise ValueError(f"{name} は 1 以上で指定してください")
    return value


# {"責務":{"manuscript_pages":"本文の字数・行数・原稿用紙の枚数を数える"},
#  "処理":["本文と引数を検査する","空の本文は 0 字・0 行・0 枚とする","\\n で段落に分ける","末尾の \\n は段落を増やさないよう除く","段落ごとに ceil(字数 / 一行の字数) の行数を数え、空の段落は 1 行とする","行数を一枚の行数で割り上げて枚数にする"],
#  "引数":{"text":"原稿の本文","per_line":"一行の字数","per_page":"一枚の行数"},
#  "戻り値":{"result":"{chars: 改行を除く字数, lines: 行数, pages: 枚数} の辞書"},
#  "エラー":{"ValueError":"本文・一行の字数・一枚の行数が不正な場合"}}
def manuscript_pages(text, per_line, per_page):
    _check_text(text)
    _check_positive(per_line, "一行の字数")
    _check_positive(per_page, "一枚の行数")
    # 改行を除いた字数
    chars = len(text) - text.count("\n")
    # 空の本文は段落も行も無い
    if text == "":
        return {"chars": 0, "lines": 0, "pages": 0}
    segments = text.split("\n")
    # 末尾が改行で終わる場合、最後の空の段落は数えない
    if text.endswith("\n"):
        segments = segments[:-1]
    lines = 0
    for seg in segments:
        # 空の段落も 1 行として数える
        lines += max(1, math.ceil(len(seg) / per_line))
    pages = math.ceil(lines / per_page)
    return {"chars": chars, "lines": lines, "pages": pages}
