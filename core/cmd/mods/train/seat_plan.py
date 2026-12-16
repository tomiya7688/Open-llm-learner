#!/usr/bin/env python3
# 座席の割り当てを決める純粋な関数。外部への通信はしない。
# {"責務":{"seat_plan":"名前の一覧と座席の数から、名前の順に座席番号を割り当てた表を作る"},
#  "処理":["名前と座席数を検査する","名前を昇順に並べる","一番から順に座席番号を割り当てる"],
#  "引数":{"names":"名前の一覧（重複なし）","seat_count":"座席の数（名前の数以上の整数）"},
#  "戻り値":{"assign_seats":"名前と座席番号の辞書の一覧（名前の順）"},"副作用":{},
#  "エラー":{"ValueError":"名前が重複・空、座席数が不足、または型が違う"}}


def assign_seats(names, seat_count):
    # {"責務":{"assign_seats":"名前の順に座席番号を割り当てる"},
    #  "処理":["名前の一覧の型・空の名前・重複を検査する","座席数が名前の数より少なければ拒否する","名前を昇順に並べる","座席番号を一から順に付ける"],
    #  "引数":{"names":"名前の一覧","seat_count":"座席の数"},
    #  "戻り値":{"rows":"{\"名前\": 名前, \"座席\": 番号} の一覧"},"副作用":{},
    #  "エラー":{"ValueError":"入力が不正"}}
    if not isinstance(names, (list, tuple)):
        raise ValueError("names は一覧で指定してください")
    if isinstance(seat_count, bool) or not isinstance(seat_count, int):
        raise ValueError("seat_count は整数で指定してください")
    for name in names:
        # 空の名前や文字列以外は割り当てられない
        if not isinstance(name, str) or name == "":
            raise ValueError("名前は空でない文字列で指定してください")
    if len(set(names)) != len(names):
        raise ValueError("名前は重複させないでください")
    if seat_count < len(names):
        raise ValueError("座席の数が名前の数より少ないため割り当てられません")
    # 名前の順に並べて、一番から番号を付ける
    rows = []
    for seat, name in enumerate(sorted(names), start=1):
        rows.append({"名前": name, "座席": seat})
    return rows
