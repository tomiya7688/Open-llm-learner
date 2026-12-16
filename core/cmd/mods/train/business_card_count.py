# 名刺の印刷枚数（U5217）。配る相手の人数と一人あたりの枚数と予備の割合から、印刷する枚数を百枚単位で求める。
# 外部への通信・ファイルの読み書きは行わない。
# 判断（仮）: 予備は「基本の枚数（人数 × 一人あたりの枚数）に予備の割合を掛けたもの」とし、基本の枚数に足す。
# 判断（仮）: 予備の割合は 0 以上 1 以下（0 から 100 パーセント）の数で、範囲外は ValueError にする。
# 判断（仮）: 人数・枚数は 0 以上の整数に限る。人数が 0 の時は印刷枚数も 0 になる。
# 判断（仮）: 小数の誤差を避けるため、割合は文字列経由の Decimal で計算する。

from decimal import Decimal
import math


# {"責務":{"_require_int":"整数で、下限以上の値かを確かめる"},
#  "処理":["bool と整数以外を拒否する","下限より小さい値を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名","minimum":"許す最小の値"},
#  "戻り値":{"value":"確かめた整数"},
#  "エラー":"整数でない・下限未満の時は ValueError"}
def _require_int(value, name, minimum):
    # bool は整数の部分型だが、枚数としては拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name}は整数で指定してください")
    if value < minimum:
        raise ValueError(f"{name}は {minimum} 以上で指定してください")
    return value


# {"責務":{"_require_ratio":"予備の割合が 0 以上 1 以下の数かを確かめる"},
#  "処理":["bool と数値以外を拒否する","有限でない値を拒否する","0 から 1 の範囲外を拒否する"],
#  "引数":{"value":"確かめる予備の割合（0 から 1 の数）"},
#  "戻り値":{"value":"確かめた割合"},
#  "エラー":"数値でない・有限でない・範囲外の時は ValueError"}
def _require_ratio(value):
    # bool は数値の部分型だが、割合としては拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("予備の割合は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError("予備の割合は有限の数値で指定してください")
    if value < 0 or value > 1:
        raise ValueError("予備の割合は 0 以上 1 以下で指定してください")
    return value


# {"責務":{"business_card_count":"人数と枚数と予備の割合から、印刷する枚数を百枚単位に切り上げて求める"},
#  "処理":["人数と一人あたりの枚数を整数として確かめる","予備の割合を 0 から 1 の数として確かめる","基本の枚数に予備の割合を掛けて足す","百枚単位に切り上げる"],
#  "引数":{"people":"配る相手の人数、0 以上の整数","cards_per_person":"一人あたりの枚数、0 以上の整数","spare_ratio":"予備の割合（0 から 1 の数。0.1 は 10 パーセント）"},
#  "戻り値":{"count":"印刷する枚数（枚）、百の倍数の整数"},
#  "エラー":"引数が範囲外・型不正の時は ValueError",
#  "補足":["人数が 0 の時は 0 を返す"]}
def business_card_count(people, cards_per_person, spare_ratio):
    # 入力を確かめる
    people = _require_int(people, "人数", 0)
    cards = _require_int(cards_per_person, "一人あたりの枚数", 0)
    ratio = _require_ratio(spare_ratio)
    # 基本の枚数と予備の枚数を、小数の誤差が出ないように Decimal で足す
    base = Decimal(people * cards)
    total = base * (Decimal(1) + Decimal(str(ratio)))
    # 百枚単位に切り上げる
    return math.ceil(total / 100) * 100


# {"責務":{"business_card_count_text":"印刷する枚数を、表示用の文字列にする"},
#  "処理":["枚数を読み、「N枚」の形の文字列にする"],
#  "引数":{"count":"business_card_count が返した枚数（枚）"},
#  "戻り値":{"text":"「N枚」の形の文字列"},
#  "エラー":"特になし（枚数は business_card_count が作った整数を前提とする）",
#  "補足":["桁区切りはつけず、算用数字で書く"]}
def business_card_count_text(count):
    # 枚数に単位の「枚」を付けて返す
    return f"{count}枚"
