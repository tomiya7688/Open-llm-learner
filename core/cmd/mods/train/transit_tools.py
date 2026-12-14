# 乗換案内（U2702）。呼び出し側が渡す便の一覧から、最も早く目的地に着く経路を求める。
# 地図や外部の時刻表は扱わない。標準ライブラリ（heapq）だけを使う。
# {"責務":{"module":"便の一覧の検査と、乗換の最低時間を守る最早到着の経路探索を行う"},
#  "処理":["_check_time: 分の整数を検査する","_check_name: 地点名を検査する","_check_trips: 便の一覧と各便の時刻・地点を検査する","_can_board: 便に乗れるかを判定する","earliest_route: 最も早く着く経路（便の列）と到着時刻を求める"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import heapq

# 便の必須の鍵
_TRIP_KEYS = ("from", "to", "dep", "arr")


# {"責務":{"_check_time":"分の整数（bool を除く・0 以上）かを検査する"},
#  "処理":["bool を拒否する","int でない値を拒否する","負の値を拒否する"],
#  "引数":{"value":"検査する値","name":"エラー文に出す項目名"},
#  "戻り値":"なし（問題があれば例外）",
#  "エラー":{"ValueError":"int でない・bool・負の値の場合"}}
def _check_time(value, name):
    # bool は int の一種だが、時刻としては意味がないので拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は分の整数で指定してください")
    if value < 0:
        raise ValueError(f"{name} は 0 以上で指定してください")


# {"責務":{"_check_name":"地点名が空でない文字かを検査する"},
#  "処理":["文字列であることを確かめる","空白だけの名前を拒否する"],
#  "引数":{"value":"検査する値","name":"エラー文に出す項目名"},
#  "戻り値":"なし（問題があれば例外）",
#  "エラー":{"ValueError":"文字列でない・空の場合"}}
def _check_name(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} は空でない文字で指定してください")


# {"責務":{"_check_trips":"便の一覧を検査し、各便の時刻と地点を確かめる"},
#  "処理":["list であることを確かめる","各便が dict で必須の鍵を持つかを確かめる","地点名・時刻を検査する","到着が出発より前の便を拒否する"],
#  "引数":{"trips":"便の list（各便は from・to・dep・arr）"},
#  "戻り値":"なし（問題があれば例外）",
#  "エラー":{"ValueError":"list でない・鍵が無い・時刻が逆・地点名や時刻が不正の場合"}}
def _check_trips(trips):
    if not isinstance(trips, list):
        raise ValueError("trips は list で指定してください")
    for i, trip in enumerate(trips):
        if not isinstance(trip, dict):
            raise ValueError(f"trips[{i}] は dict で指定してください")
        for key in _TRIP_KEYS:
            if key not in trip:
                raise ValueError(f"trips[{i}] に {key} がありません")
        _check_name(trip["from"], f"trips[{i}].from")
        _check_name(trip["to"], f"trips[{i}].to")
        _check_time(trip["dep"], f"trips[{i}].dep")
        _check_time(trip["arr"], f"trips[{i}].arr")
        if trip["arr"] < trip["dep"]:
            raise ValueError(f"trips[{i}] は到着が出発より前です")


# {"責務":{"_can_board":"その便に、今の地点から乗れるかを判定する"},
#  "処理":["出発地では最初の出発時刻から乗れる","乗換の地点では到着後 transfer_min 分以上たってから乗れる"],
#  "引数":{"dep":"便の出発時刻（分）","earliest":"乗れる最も早い時刻（分）"},
#  "戻り値":"乗れれば True",
#  "エラー":{},
#  "補足":"earliest がちょうど dep と同じなら乗れる（一分足りなければ乗れない）。"}
def _can_board(dep, earliest):
    return dep >= earliest


# {"責務":{"earliest_route":"乗換の最低時間を守り、最も早く目的地に着く経路を求める"},
#  "処理":["引数と便の一覧を検査する","出発地を出発時刻で始め、最早到着の順に便をたどる（ダイクストラ法）","乗換の地点では到着後 transfer_min 分以上の便だけに乗る","目的地に着いた時点の経路を前の便から組み立てる"],
#  "引数":{"trips":"便の list。各便は {\"from\": 地点名, \"to\": 地点名, \"dep\": 出発（分）, \"arr\": 到着（分）}",
#         "origin":"出発地の地点名","dest":"到着地の地点名","depart_min":"出発できる最も早い時刻（分）","transfer_min":"乗換の最低時間（分・既定 0）"},
#  "戻り値":"(経路, 到着時刻) の組。経路は便の dict の list（最も早く着く順）。経路が無ければ None。出発地と到着地が同じなら ([], depart_min)",
#  "エラー":{"ValueError":"便の時刻が逆・負の時間・地点名が空・引数の型が不正な場合"},
#  "補足":"最も早く着く経路を探すので、同じ地点に早く着いた経路だけを残す。同じ到着時刻の候補は最初に見つけたものを使う。"}
def earliest_route(trips, origin, dest, depart_min, transfer_min=0):
    _check_trips(trips)
    _check_name(origin, "origin")
    _check_name(dest, "dest")
    _check_time(depart_min, "depart_min")
    _check_time(transfer_min, "transfer_min")

    if origin == dest:
        # 動かずに着いているので、便は使わない
        return [], depart_min

    # 地点ごとの最も早い到着時刻と、そこへ着いた便の番号（経路の復元に使う）
    best = {origin: depart_min}
    via = {}
    # 同じ時刻の候補は登録順に出すため、連番を付ける
    heap = [(depart_min, 0, origin)]
    counter = 1
    done = set()

    while heap:
        t, _, station = heapq.heappop(heap)
        if station in done:
            continue
        done.add(station)
        if station == dest:
            break
        # 出発地は最初の出発時刻から乗れる。乗換の地点は到着後 transfer_min 分以上たってから乗る
        earliest = depart_min if station == origin else t + transfer_min
        for idx, trip in enumerate(trips):
            if trip["from"] != station or not _can_board(trip["dep"], earliest):
                continue
            arr = trip["arr"]
            to = trip["to"]
            if to in done:
                continue
            if to not in best or arr < best[to]:
                best[to] = arr
                via[to] = idx
                heapq.heappush(heap, (arr, counter, to))
                counter += 1

    if dest not in best or dest not in done:
        return None

    # 目的地から前の便をたどり、経路を出発地の順に並べる
    route = []
    station = dest
    while station != origin:
        trip = trips[via[station]]
        route.append(dict(trip))
        station = trip["from"]
    route.reverse()
    return route, best[dest]
