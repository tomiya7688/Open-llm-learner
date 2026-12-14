# 周遊ルートの並べ方（U2601）。地図や時刻表は使わず、呼び出し側が渡した距離の表だけで順を決める。
# 標準ライブラリだけで動く。

import math


# 距離の表を検査し、地点の数を返す。
# {"責務":{"_check_matrix":"距離の表が正方で、値が負でない有限の数だけかを確かめる"},
#  "処理":["表が空でない列であることを確かめる","各行が表の大きさと同じ長さかを確かめる","各値が有限で負でない実数かを確かめる"],
#  "引数":{"distances":"地点どうしの距離の正方行列（list か tuple の列）"},
#  "戻り値":{"n":"地点の数（int）"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{"ValueError":"表が空、正方でない、値が負・非数・無限大の時"}}
def _check_matrix(distances):
    # 表そのものが列でなければ、以降の検査ができない
    if not isinstance(distances, (list, tuple)):
        raise ValueError("distances は list か tuple にしてください")
    n = len(distances)
    # 地点が一つも無い表は、ルートを作れない
    if n == 0:
        raise ValueError("distances は一つ以上の地点を持つ必要があります")
    for row in distances:
        # 行が列でない、または長さが表の大きさと違えば正方ではない
        if not isinstance(row, (list, tuple)) or len(row) != n:
            raise ValueError("distances は正方行列にしてください")
        for value in row:
            # 真偽値は数として扱わない。NaN と無限大も距離として使えない
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError("距離は数にしてください")
            if not math.isfinite(value) or value < 0:
                raise ValueError("距離は負でない有限の数にしてください")
    return n


# 距離の表から、全地点を一度ずつ回る順を最近傍法で作る。最適解の保証はしない。
# {"責務":{"route_order":"地点どうしの距離から、近い地点を順に訪れる周遊ルートを作る"},
#  "処理":["_check_matrix で距離の表と start を検査する","start から出発する","未訪問の地点のうち、現在地から最も近い地点へ進む（同距離は番号の小さい方）","全地点を訪れるまで繰り返す","進んだ区間の距離を合計する"],
#  "引数":{"distances":"地点どうしの距離の正方行列（対称でなくてもよい）","start":"出発する地点の番号（既定 0）"},
#  "戻り値":{"order":"訪れる地点の番号の列（list of int、start が先頭）","total":"列の隣どうしの距離の合計（数、帰着はしない）"},
#  "副作用":{"ファイル":"なし"},
#  "エラー":{"ValueError":"表が正方でない・空・値が不正、または start が範囲外か整数でない時"},
#  "補足":["地点が一つだけの時は、その一つの列と合計 0 を返す","最近傍法の近似であり、最短の周遊ルートを保証しない","帰着の距離は合計に含めない"]}
def route_order(distances, start=0):
    n = _check_matrix(distances)
    # start は真偽値を除く整数で、地点の範囲内でなければならない
    if isinstance(start, bool) or not isinstance(start, int) or not 0 <= start < n:
        raise ValueError("start は地点の範囲内の整数にしてください")

    # 出発地点を訪問済みにして、ルートの先頭に置く
    order = [start]
    visited = [False] * n
    visited[start] = True
    total = 0
    current = start

    # 残りの地点を一つずつ、現在地から最も近い未訪問の地点へ進む
    for _ in range(n - 1):
        best = None
        for j in range(n):
            # 訪問済みの地点は候補にしない
            if visited[j]:
                continue
            # 厳密に小さい時だけ入れ替えるので、同距離では番号の小さい方が残る
            if best is None or distances[current][j] < distances[current][best]:
                best = j
        visited[best] = True
        total += distances[current][best]
        order.append(best)
        current = best

    return order, total
