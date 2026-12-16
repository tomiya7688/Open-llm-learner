# ボイラー点検の周期（U5016）。据え付けからの使用時間の累計で、次の点検の日と区分を求める。
# 外部への通信・ファイルの読み書きは行わない。
# {"責務":{"module":"据え付けの日、一日の使用時間、燃料から次の点検の日と点検の区分を求める"},
#  "処理":["_FUEL_LIMIT_HOURS: 燃料ごとの規定の使用時間（時間）を持つ","_check_hours_per_day: 一日の使用時間が 0 より大きく 24 以下かを確かめる","boiler_inspection_cycle: 規定の時間を超える日数から点検日を求め、区分と表示を作る"],
#  "補足":"判断（仮）: 規定の使用時間は、灯油と重油が 2000 時間、ガスが 3000 時間とする。累計は据え付けの日からの経過日数に一日の使用時間を掛けて求める。点検は累計が規定の時間を超えた日とする。期限を過ぎている時は、点検の日を判定日とし区分を「期限超過（直ちに点検）」とする。単位は日。"}

import datetime
import math


# 燃料ごとの規定の使用時間（時間）。設計書に値が無いため仮に決めた。
_FUEL_LIMIT_HOURS = {"灯油": 2000, "重油": 2000, "ガス": 3000}


# {"責務":{"_check_hours_per_day":"一日の使用時間が数値で、0 より大きく 24 以下かを確かめる"},
#  "処理":["bool を含む数値以外を拒否する","nan や無限大を拒否する","0 以下、または 24 を超える値を拒否する"],
#  "引数":{"hours":"一日の使用時間（時間）"},
#  "エラー":"数値でない、有限でない、0 以下、または 24 を超える時は ValueError"}
def _check_hours_per_day(hours):
    # bool は数値として扱わない
    if isinstance(hours, bool) or not isinstance(hours, (int, float)):
        raise ValueError("一日の使用時間は数値で指定してください")
    if not math.isfinite(hours):
        raise ValueError("一日の使用時間は有限の数値で指定してください")
    if hours <= 0 or hours > 24:
        raise ValueError("一日の使用時間は 0 より大きく 24 以下で指定してください")


# {"責務":{"boiler_inspection_cycle":"使用時間の累計が規定の時間を超える日から、次の点検の日と区分を求める"},
#  "処理":["据え付けの日と判定日が日付で、判定日が据え付けの日以後かを確かめる","燃料が規定の表にあるかを確かめる","一日の使用時間を確かめる","規定の時間を超えるまでの経過日数を求める","点検の日が判定日以前なら期限超過とし、判定日を点検の日とする","判定日から点検の日までの日数と表示の文を作る"],
#  "引数":{"install_date":"据え付けの日（datetime.date）","hours_per_day":"一日の使用時間（時間）、0 より大きく 24 以下","fuel":"燃料の種類（灯油、重油、ガスのいずれか）","as_of":"判定日（datetime.date）、据え付けの日以後"},
#  "戻り値":{"next_inspection_date":"次の点検の日（datetime.date）","days_until":"判定日から点検の日までの日数（0 以上の整数）","kind":"点検の区分（定期点検、または期限超過（直ちに点検））","unit":"単位（日）","text":"表示の文"},
#  "エラー":"日付の型が違う、判定日が据え付けより前、燃料が表にない、または一日の使用時間が範囲外の時は ValueError",
#  "補足":["規定の時間を超えるまでの経過日数は、規定の時間を一日の使用時間で割った商に一を足した値とする（超えた日に点検）"]}
def boiler_inspection_cycle(install_date, hours_per_day, fuel, as_of):
    # 日付の型を確かめる（datetime.datetime は日付として扱わない）
    if not isinstance(install_date, datetime.date) or isinstance(install_date, datetime.datetime):
        raise ValueError("据え付けの日は datetime.date で指定してください")
    if not isinstance(as_of, datetime.date) or isinstance(as_of, datetime.datetime):
        raise ValueError("判定日は datetime.date で指定してください")
    if as_of < install_date:
        raise ValueError("判定日は据え付けの日以後で指定してください")
    # 燃料が規定の表にあるかを確かめる
    if not isinstance(fuel, str) or fuel not in _FUEL_LIMIT_HOURS:
        raise ValueError("燃料は灯油、重油、ガスのいずれかで指定してください")
    _check_hours_per_day(hours_per_day)
    limit = _FUEL_LIMIT_HOURS[fuel]
    # 累計が規定の時間を超える最初の経過日数（超えた日に点検する）
    days_to_inspect = math.floor(limit / hours_per_day) + 1
    due = install_date + datetime.timedelta(days=days_to_inspect)
    # 点検の日が判定日以前なら期限を過ぎているので、判定日を点検の日とする
    if due <= as_of:
        next_date = as_of
        kind = "期限超過（直ちに点検）"
    else:
        next_date = due
        kind = "定期点検"
    days_until = (next_date - as_of).days
    text = "次の点検は " + next_date.isoformat() + "（あと " + str(days_until) + " 日、" + kind + "）"
    return {
        "next_inspection_date": next_date,
        "days_until": days_until,
        "kind": kind,
        "unit": "日",
        "text": text,
    }
