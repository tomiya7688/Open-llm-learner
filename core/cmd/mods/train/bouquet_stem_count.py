# 予算で買える花の本数を求める（U5208）。予算・花一本の値段・包装の値段を引数で受け取り、結果を辞書で返す。
# 外部への通信・ファイルの読み書き・GPU は使わない。
# 設計書に無い値の仮の決め: 金額は円の整数で受け取る。包装の値段が予算を超える時は、花を一本も買えないので 0 本を返す（エラーにしない）。
# {"責務":{"module":"予算から包装の値段を引き、買える花の本数を求める"},
#  "処理":["_require_yen: 金額として使える整数（真偽値を除く）で、指定の下限以上か確かめる","bouquet_stem_count: 予算から包装の値段を引き、花一本の値段で割って切り捨てる"],
#  "補足":"花一本の値段は 0 より大きい必要がある（0 で割れないため）。予算が包装の値段より少ない時は 0 本になる。"}


# {"責務":{"_require_yen":"金額として使える整数かを確かめ、下限より小さい値を拒否する"},
#  "処理":["真偽値・小数・文字列など、整数でない値を拒否する","下限より小さい値を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す引数の名前","minimum":"許す最小値","allow_zero":"下限ちょうどの 0 を許すか"},
#  "戻り値":{"int":"確かめた整数"},
#  "エラー":"整数でない、または下限より小さい時は ValueError"}
def _require_yen(value, name, minimum, allow_zero):
    # 真偽値は整数として扱わない（True を 1 として通さない）
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数（円）で指定してください")
    if value < minimum or (value == minimum and not allow_zero):
        raise ValueError(f"{name} が範囲外です")
    return value


# {"責務":{"bouquet_stem_count":"予算から包装の値段を引き、買える花の本数を求める"},
#  "処理":["各引数を整数（円）として確かめる","予算から包装の値段を引く","残りを花一本の値段で割って切り捨て、本数にする","残りが負の時は、花を一本も買えないので 0 本にする"],
#  "引数":{"budget_yen":"予算（円、0 以上の整数）","stem_price_yen":"花一本の値段（円、1 以上の整数）","wrap_price_yen":"包装の値段（円、0 以上の整数）"},
#  "戻り値":{"本数":"買える花の本数（整数、単位は本）","表示":"表示用の文字列（例: 5 本）"},
#  "エラー":"整数でない、または範囲外の値の時は ValueError"}
def bouquet_stem_count(budget_yen, stem_price_yen, wrap_price_yen):
    budget = _require_yen(budget_yen, "予算", 0, allow_zero=True)
    stem_price = _require_yen(stem_price_yen, "花一本の値段", 0, allow_zero=False)
    wrap_price = _require_yen(wrap_price_yen, "包装の値段", 0, allow_zero=True)

    # 予算から包装の値段を引く。残りが負なら花は一本も買えない
    remaining = budget - wrap_price
    if remaining < 0:
        return {"本数": 0, "表示": "0 本"}

    # 花一本の値段で割って切り捨てる
    stems = remaining // stem_price
    return {"本数": stems, "表示": f"{stems} 本"}
