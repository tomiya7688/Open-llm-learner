# 部活の練習時間を集計する（U4710）。日ごとの練習の分数を引数で受け取り、週の合計と一日の平均を辞書で返す。
# 外部への通信・保存は行わない。現在日時は使わない。
# 判断（設計書に無い値を仮に決めた点）:
#   - 入力は一週間分の日ごとの分数（0 以上の整数）のリストとする。練習が無い日は 0 を入れる。
#   - 日数はリストの長さとし、0 日（空のリスト）は拒否する。
#   - 一日の平均は小数第一位まで（0.05 は切り上げ）とする。
# {"責務":{"module":"日ごとの練習の分数から、週の合計と一日の平均を求める"},
#  "処理":["_check_minutes: 一日ごとの分数が 0 以上の整数か確かめる","club_practice_totals: 空のリストを拒否し、合計と平均を求める"],
#  "補足":"平均は練習が無い日（0 分）も日数に数える。"}
from decimal import ROUND_HALF_UP, Decimal


# {"責務":{"_check_minutes":"一日ごとの練習の分数が 0 以上の整数か確かめ、そうでなければ拒否する"},
#  "処理":["bool を除く整数か確かめる","0 未満なら拒否する"],
#  "引数":{"value":"一日の練習の分数"},
#  "戻り値":{"なし":"検査だけを行い、値を返さない"},
#  "エラー":"整数でない、bool、または 0 未満の時は ValueError"}
def _check_minutes(value):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("練習の分数は整数で指定してください")
    if value < 0:
        raise ValueError("練習の分数は 0 以上で指定してください")


# {"責務":{"club_practice_totals":"日ごとの練習の分数から、週の合計と一日の平均を求める"},
#  "処理":["入力がリストか確かめ、各日の分数を検査する","日数が 0 なら拒否する","分数を合計し、日数で割って小数第一位に四捨五入する"],
#  "引数":{"minutes_per_day":"日ごとの練習の分数のリスト（各要素は 0 以上の整数）"},
#  "戻り値":{"週の合計":"練習の分数の合計（整数）","一日の平均":"一日の平均の分数（小数第一位まで）"},
#  "エラー":"リストでない、空、または要素が整数でない・負の数の時は ValueError"}
def club_practice_totals(minutes_per_day):
    if not isinstance(minutes_per_day, list):
        raise ValueError("練習の分数は日ごとのリストで指定してください")

    # 日数が 0 の集計は平均を定義できないので拒否する
    if len(minutes_per_day) == 0:
        raise ValueError("日数が 0 のため集計できません")

    for minutes in minutes_per_day:
        _check_minutes(minutes)

    total = sum(minutes_per_day)
    # 十進数で割り、小数第一位に四捨五入する
    average = Decimal(total) / Decimal(len(minutes_per_day))
    average_rounded = float(average.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))

    return {"週の合計": total, "一日の平均": average_rounded}
