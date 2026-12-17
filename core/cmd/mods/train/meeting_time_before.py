# 集合時刻を逆算する（U5508）。到着の時刻から移動と準備の分を引き、集合の時刻（HH:MM）を返す。
# 外部への通信・保存は行わない。純粋な関数。
# 判断: 移動の分と準備の分は、それぞれ 0〜720 分（12 時間）の整数とする。
# 判断: 到着の時刻は 00:00〜23:59 の HH:MM 文字列とする。
# {"責務":{"module":"到着時刻と移動・準備の分から集合時刻（HH:MM）を逆算する"},
#  "処理":["_parse_hhmm: HH:MM を 0〜1439 の分に変換する","_check_minutes: 移動・準備の分が整数で範囲の中か確かめる","meeting_time_before: 集合 = 到着 − (移動 + 準備) 分を 1440 で割った余りを HH:MM にする"],
#  "補足":"0 時を跨ぐ時は前日の時刻になる（例: 00:10 の 30 分前は 23:40）。"}
import re

_MINUTES_PER_DAY = 1440
_HHMM_PATTERN = re.compile(r"^\d{2}:\d{2}$")

# 判断: 移動・準備の分の上限は 720 分（12 時間）
_MINUTES_MIN = 0
_MINUTES_MAX = 720


# {"責務":{"_parse_hhmm":"HH:MM の文字列を、0 時からの分（0〜1439）に変換する"},
#  "処理":["HH:MM の形か確かめる","時と分に分け、範囲（時 0〜23、分 0〜59）を確かめる","時 × 60 + 分 を返す"],
#  "引数":{"text":"HH:MM の文字列"},
#  "戻り値":{"minutes":"0 時からの分（整数）"},
#  "エラー":"形式が違う、または時刻として存在しない時は ValueError"}
def _parse_hhmm(text):
    # 文字列でない値や形式の違う値は、推測せずに拒否する
    if not isinstance(text, str) or not _HHMM_PATTERN.match(text):
        raise ValueError("時刻は HH:MM の文字列で指定してください")
    hour = int(text[0:2])
    minute = int(text[3:5])
    if hour > 23 or minute > 59:
        raise ValueError("時刻は 00:00 から 23:59 の間で指定してください")
    return hour * 60 + minute


# {"責務":{"_check_minutes":"移動・準備の分が整数で、0〜720 の範囲に入っているかを確かめる"},
#  "処理":["bool を除く整数であるか確かめる","範囲の外なら拒否する"],
#  "引数":{"value":"確かめる分","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた分（整数）"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def _check_minutes(value, name):
    # bool は int の一種だが、真偽値を分として受け取らない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name}は整数（分）で指定してください")
    if value < _MINUTES_MIN or value > _MINUTES_MAX:
        raise ValueError(f"{name}は {_MINUTES_MIN} 以上 {_MINUTES_MAX} 以下で指定してください")
    return value


# {"責務":{"meeting_time_before":"到着時刻と移動・準備の分から集合時刻（HH:MM）を逆算する"},
#  "処理":["到着時刻を分に直す","移動と準備の分を範囲の中で確かめる","到着 − (移動 + 準備) を 1440 で割った余りを求める","HH:MM の形に整えて返す"],
#  "引数":{"arrival":"到着の時刻（HH:MM）","travel_min":"移動の分（整数、0〜720）","prep_min":"準備の分（整数、0〜720）"},
#  "戻り値":{"meeting":"集合の時刻（HH:MM の文字列）"},
#  "エラー":"時刻の形式が不正、または分が整数でない・範囲外の時は ValueError"}
def meeting_time_before(arrival, travel_min, prep_min):
    arrival_min = _parse_hhmm(arrival)
    travel_min = _check_minutes(travel_min, "移動の分")
    prep_min = _check_minutes(prep_min, "準備の分")

    # 負になった時も 1440 で割った余りで前日の時刻に戻す
    meeting_min = (arrival_min - (travel_min + prep_min)) % _MINUTES_PER_DAY
    return f"{meeting_min // 60:02d}:{meeting_min % 60:02d}"
