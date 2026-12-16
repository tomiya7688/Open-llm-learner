# 字幕の文字数換算（U4724）。字幕の文と一行の文字数から、必要な行数と表示時間の目安を返す。
# 外部への通信・保存は行わない。
# 判断（設計書に無い値）: 文字数は前後の空白を除いた長さとする。表示時間の目安は一秒に 4 文字読める、と仮に決めて小数第一位で返す。
# {"責務":{"module":"字幕の文字数から行数と表示時間の目安を求める"},
#  "処理":["_check_text: 字幕の文が空でない文字列か確かめる","_check_chars_per_line: 一行の文字数が正の整数か確かめる","subtitle_chars_per_line: 行数を切り上げ、表示時間の目安を求める"],
#  "補足":"関数名は設計書の指定どおり。戻り値の lines が行数、seconds が表示時間の目安。"}
import math
from decimal import Decimal, ROUND_HALF_UP

# 一秒に読める文字数（判断: 設計書に無いため仮に 4 文字/秒とする）
READING_CHARS_PER_SECOND = 4


# {"責務":{"_check_text":"字幕の文が空でない文字列か確かめ、前後の空白を除いて返す"},
#  "処理":["文字列でなければ拒否する","前後の空白を除く","空なら拒否する"],
#  "引数":{"text":"字幕の文"},
#  "戻り値":{"text":"前後の空白を除いた字幕の文"},
#  "エラー":"文字列でない、または空の時は ValueError"}
def _check_text(text):
    if not isinstance(text, str):
        raise ValueError("字幕の文は文字列で指定してください")
    stripped = text.strip()
    if stripped == "":
        raise ValueError("字幕の文が空です")
    return stripped


# {"責務":{"_check_chars_per_line":"一行の文字数が 1 以上の整数か確かめる"},
#  "処理":["bool は整数として扱わず拒否する","int でなければ拒否する","1 より小さければ拒否する"],
#  "引数":{"chars_per_line":"一行の文字数"},
#  "戻り値":{"chars_per_line":"確かめた値（そのまま返す）"},
#  "エラー":"整数でない、または 1 より小さい時は ValueError"}
def _check_chars_per_line(chars_per_line):
    if isinstance(chars_per_line, bool) or not isinstance(chars_per_line, int):
        raise ValueError("一行の文字数は整数で指定してください")
    if chars_per_line < 1:
        raise ValueError("一行の文字数は 1 以上で指定してください")
    return chars_per_line


# {"責務":{"subtitle_chars_per_line":"字幕の文の文字数から、必要な行数と表示時間の目安を求める"},
#  "処理":["字幕の文と一行の文字数を検査する","文字数を一行の文字数で割り、行数を切り上げる","文字数を一秒あたりの読める文字数で割り、小数第一位に丸める"],
#  "引数":{"text":"字幕の文（空でない文字列）","chars_per_line":"一行に入れる文字数（1 以上の整数）"},
#  "戻り値":{"lines":"必要な行数（整数）","seconds":"表示時間の目安（秒、小数第一位）"},
#  "エラー":"字幕の文が空・非文字列、または一行の文字数が 1 未満・非整数の時は ValueError"}
def subtitle_chars_per_line(text, chars_per_line):
    stripped = _check_text(text)
    chars_per_line = _check_chars_per_line(chars_per_line)

    # 文字数を一行の文字数で割り、行数は切り上げる
    char_count = len(stripped)
    lines = math.ceil(char_count / chars_per_line)

    # 文字数を読める速さで割り、表示時間の目安を小数第一位に四捨五入する
    seconds = Decimal(char_count) / Decimal(READING_CHARS_PER_SECOND)
    seconds = float(seconds.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))

    return {"lines": lines, "seconds": seconds}
