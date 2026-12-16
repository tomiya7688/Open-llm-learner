# 本棚の段数（U5219）。本の冊数と一冊の平均の厚さと段の高さから、必要な段数を求める。
# 外部への通信・ファイルの読み書きは行わない。
# 判断（仮）: 段数は「冊数 × 平均の厚さ」を段の高さで割り、切り上げた整数とする。
# 判断（仮）: 冊数は 0 以上の整数に限る。冊数が 0 の時は 0 段とする。
# 判断（仮）: 厚さ・段の高さは正の有限の数に限る。小数の誤差を避けるため、文字列経由の Decimal で計算する。

from decimal import Decimal
import math


# {"責務":{"_require_positive_number":"正の有限の数かを確かめる"},
#  "処理":["bool と数値以外を拒否する","有限でない値を拒否する","0 以下を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値"},
#  "エラー":"数値でない・有限でない・0 以下の時は ValueError"}
def _require_positive_number(value, name):
    # bool は数値の部分型だが、寸法としては拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name}は有限の数値で指定してください")
    if value <= 0:
        raise ValueError(f"{name}は 0 より大きい値で指定してください")
    return value


# {"責務":{"_require_int":"整数で、下限以上の値かを確かめる"},
#  "処理":["bool と整数以外を拒否する","下限より小さい値を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名","minimum":"許す最小の値"},
#  "戻り値":{"value":"確かめた整数"},
#  "エラー":"整数でない・下限未満の時は ValueError"}
def _require_int(value, name, minimum):
    # bool は整数の部分型だが、冊数としては拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name}は整数で指定してください")
    if value < minimum:
        raise ValueError(f"{name}は {minimum} 以上で指定してください")
    return value


# {"責務":{"bookshelf_shelves":"本の冊数と平均の厚さと段の高さから、必要な段数を切り上げて求める"},
#  "処理":["冊数を 0 以上の整数として、厚さと段の高さを正の数として確かめる","冊数に平均の厚さを掛けた合計を求める","合計を段の高さで割り、切り上げる"],
#  "引数":{"book_count":"本の冊数、0 以上の整数","thickness_mm":"一冊の平均の厚さ（ミリメートル）、正の数","shelf_height_mm":"段の高さ（ミリメートル）、正の数"},
#  "戻り値":{"shelves":"必要な段数（段）、0 以上の整数"},
#  "エラー":"引数が型不正・範囲外の時は ValueError",
#  "補足":["冊数が 0 の時は 0 を返す"]}
def bookshelf_shelves(book_count, thickness_mm, shelf_height_mm):
    # 入力を確かめる
    count = _require_int(book_count, "冊数", 0)
    thickness = _require_positive_number(thickness_mm, "平均の厚さ")
    height = _require_positive_number(shelf_height_mm, "段の高さ")
    # 冊数に平均の厚さを掛けた合計を、段の高さで割って切り上げる
    total = Decimal(str(thickness)) * count
    return math.ceil(total / Decimal(str(height)))


# {"責務":{"bookshelf_shelves_text":"必要な段数を、表示用の文字列にする"},
#  "処理":["段数を読み、「N段」の形の文字列にする"],
#  "引数":{"shelves":"bookshelf_shelves が返した段数（段）"},
#  "戻り値":{"text":"「N段」の形の文字列"},
#  "エラー":"特になし（段数は bookshelf_shelves が作った整数を前提とする）",
#  "補足":["単位は段で明示する"]}
def bookshelf_shelves_text(shelves):
    # 段数に単位の「段」を付けて返す
    return f"{shelves}段"
