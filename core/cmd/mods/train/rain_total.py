# 雨量の合計と最大を求める（U4512）。日ごとの雨量（mm）の一覧を受け取り、合計と最大の値を辞書で返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"日ごとの雨量（mm）の一覧から合計と最大の値を求める"},
#  "処理":["rain_total_mm: 一覧の空、負の値、数値でない値を拒否し、合計と最大を求める"],
#  "補足":"雨量の欠測を 0 として補うことはしない。欠測を含む一覧は呼び出し側で整えて渡す。"}
import math


# {"責務":{"rain_total_mm":"日ごとの雨量（mm）の一覧から合計と最大の値を求める"},
#  "処理":["一覧が空でないか確かめる","各値が 0 以上の有限の数か確かめる","合計と最大を求めて辞書にする"],
#  "引数":{"daily_mm":"日ごとの雨量（mm）の一覧（数値のリスト）"},
#  "戻り値":{"合計":"雨量の合計（mm）","最大":"日ごとの雨量の最大（mm）"},
#  "エラー":"一覧が空、値が負、数値でない、有限でない時は ValueError"}
def rain_total_mm(daily_mm):
    # 一覧でない入力は推測せずに拒否する
    if not isinstance(daily_mm, (list, tuple)):
        raise ValueError("雨量は一覧で指定してください")
    if len(daily_mm) == 0:
        raise ValueError("雨量の一覧が空です")

    # 各値を検査し、負の値や数値でない値が一つでもあれば拒否する
    values = []
    for value in daily_mm:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("雨量は数値で指定してください")
        if not math.isfinite(value) or value < 0:
            raise ValueError("雨量は 0 以上の有限の数で指定してください")
        values.append(float(value))

    return {"合計": sum(values), "最大": max(values)}
