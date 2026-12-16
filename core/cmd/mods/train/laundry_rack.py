# 物干しの必要な本数を求める（U4522）。干す物の数と一本に掛けられる数を引数で受け取り、本数を返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"干す物の数と一本の数から必要な物干しの本数を求める"},
#  "処理":["racks_needed: 数を一本の数で割り、切り上げる"],
#  "補足":"割り切れない時は一本増やす。推測で本数を減らさない。"}
import math


# {"責務":{"racks_needed":"干す物の数を一本に掛けられる数で割り、切り上げて本数を求める"},
#  "処理":["干す物の数が整数で 0 以上か確かめる","一本に掛けられる数が整数で 1 以上か確かめる","数を一本の数で割り、切り上げる"],
#  "引数":{"items":"干す物の数（整数、0 以上）","per_rack":"一本に掛けられる数（整数、1 以上）"},
#  "戻り値":{"int":"必要な物干しの本数"},
#  "エラー":"整数でない、bool、負の数、一本に掛けられる数が 0 以下の時は ValueError"}
def racks_needed(items, per_rack):
    # bool は整数として扱わず、推測せずに拒否する
    if isinstance(items, bool) or not isinstance(items, int):
        raise ValueError("干す物の数は整数で指定してください")
    if isinstance(per_rack, bool) or not isinstance(per_rack, int):
        raise ValueError("一本に掛けられる数は整数で指定してください")
    if items < 0:
        raise ValueError("干す物の数は 0 以上で指定してください")
    if per_rack <= 0:
        raise ValueError("一本に掛けられる数は 1 以上で指定してください")

    # 割り切れない余りがあれば、もう一本必要になる
    return math.ceil(items / per_rack)
