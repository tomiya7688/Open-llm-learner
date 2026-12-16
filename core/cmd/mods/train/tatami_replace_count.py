# 畳の表替えに要る枚数を求める（U5207）。部屋の畳の数と傷んだ畳の数を引数で受け取り、結果を辞書で返す。
# 外部への通信・ファイルの読み書き・GPU は使わない。
# 設計書の式どおり、傷んだ畳の数が部屋の畳の数を超える時は部屋の数に抑える。
# 黙って値を変えないよう、抑えたかどうかを「抑えた」で返す（仮の決め）。
# {"責務":{"module":"部屋の畳の数と傷んだ畳の数から、表替えに要る枚数を求める"},
#  "処理":["_require_count: 整数（真偽値を除く）で、0 以上か確かめる","tatami_replace_count: 傷んだ畳の数を部屋の畳の数で抑え、そのまま枚数にする"],
#  "補足":"部屋の畳の数が 0 の時は、傷んだ畳の数に関わらず 0 枚になる。"}


# {"責務":{"_require_count":"枚数として使える整数かを確かめ、負の値を拒否する"},
#  "処理":["真偽値・小数・文字列など、整数でない値を拒否する","0 より小さい値を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す引数の名前"},
#  "戻り値":{"int":"確かめた整数"},
#  "エラー":"整数でない、または負の時は ValueError"}
def _require_count(value, name):
    # 真偽値は整数として扱わない（True を 1 として通さない）
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください")
    if value < 0:
        raise ValueError(f"{name} は 0 以上で指定してください")
    return value


# {"責務":{"tatami_replace_count":"部屋の畳の数と傷んだ畳の数から、表替えに要る枚数を求める"},
#  "処理":["二つの引数を整数として確かめる","傷んだ畳の数が部屋の畳の数を超えるかを見る","超える時は部屋の畳の数に抑え、そのまま枚数にする"],
#  "引数":{"room_tatami_count":"部屋の畳の数（枚、0 以上の整数）","damaged_count":"傷んだ畳の数（枚、0 以上の整数）"},
#  "戻り値":{"枚数":"表替えに要る畳の枚数（整数、単位は枚）","抑えた":"傷んだ畳の数を部屋の畳の数に抑えたなら true","表示":"表示用の文字列（例: 3 枚）"},
#  "エラー":"整数でない、または負の値の時は ValueError"}
def tatami_replace_count(room_tatami_count, damaged_count):
    room = _require_count(room_tatami_count, "部屋の畳の数")
    damaged = _require_count(damaged_count, "傷んだ畳の数")

    # 傷んだ畳の数は部屋の畳の数を超えないように抑える
    count = min(damaged, room)
    capped = damaged > room
    return {"枚数": count, "抑えた": capped, "表示": f"{count} 枚"}
