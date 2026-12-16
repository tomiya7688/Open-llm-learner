# 服薬の時刻表を求める（U4711）。一日の回数と起床・就寝の時刻を受け取り、飲む時刻の一覧を返す。
# 外部への通信・現在時刻の取得・保存は行わない。
# {"責務":{"module":"起床から就寝までを一日の回数で割り、飲む時刻を並べる"},
#  "処理":["_parse_hhmm: HH:MM の文字列を当日の分に変換する","dose_times: 回数と起床・就寝の時刻から飲む時刻を求める"],
#  "補足":"判断: 回数が 1 の時は起床の時刻に一回だけ飲む。回数が 2 以上の時は起床と就寝の時刻を両端に含めて等間隔に並べる。就寝が起床より前（日をまたぐ）の時は、就寝に一日を足して差を取る。回数は 1〜24 に限る。"}
import re

_MINUTES_PER_DAY = 1440
_MAX_DOSES = 24
_TIME_PATTERN = re.compile(r"^\d{2}:\d{2}$")


# {"責務":{"_parse_hhmm":"HH:MM の文字列を、午前零時からの分に変換する"},
#  "処理":["文字列が HH:MM の形か確かめる","時と分が範囲内か確かめ、分に直す"],
#  "引数":{"text":"HH:MM の文字列（00:00〜23:59）"},
#  "戻り値":{"minutes":"午前零時からの分（整数）"},
#  "エラー":"形式が違う、または時や分が範囲外の時は ValueError"}
def _parse_hhmm(text):
    # 文字列でない値や形式の違う値は、推測せずに拒否する
    if not isinstance(text, str) or not _TIME_PATTERN.match(text):
        raise ValueError("時刻は HH:MM の文字列で指定してください")
    hour = int(text[0:2])
    minute = int(text[3:5])
    if hour > 23 or minute > 59:
        raise ValueError("時刻の範囲は 00:00〜23:59 です")
    return hour * 60 + minute


# {"責務":{"dose_times":"一日の回数と起床・就寝の時刻から、服薬の時刻の一覧を求める"},
#  "処理":["回数が 1〜24 の整数か確かめる","起床と就寝を分に直し、就寝が前なら一日を足して起床からの差を求める","差が 0 なら拒否する","回数が 1 なら起床の時刻だけを返す","回数が 2 以上なら差を回数マイナス 1 で割った間隔で並べ、HH:MM に直す"],
#  "引数":{"doses_per_day":"一日に飲む回数（1〜24 の整数）","wake":"起床の時刻（HH:MM）","sleep":"就寝の時刻（HH:MM）"},
#  "戻り値":{"times":"飲む時刻の HH:MM の文字列の一覧（時刻順）"},
#  "エラー":"回数が整数でない・範囲外、時刻の形式が不正、起床と就寝が同じ時刻の時は ValueError"}
def dose_times(doses_per_day, wake, sleep):
    # 真偽値は整数に見えても回数として扱わない
    if isinstance(doses_per_day, bool) or not isinstance(doses_per_day, int):
        raise ValueError("回数は整数で指定してください")
    if not 1 <= doses_per_day <= _MAX_DOSES:
        raise ValueError("回数は 1〜24 の範囲で指定してください")

    start = _parse_hhmm(wake)
    end = _parse_hhmm(sleep)
    # 就寝が起床より前なら日をまたぐので、一日の分を足して差を取る
    span = (end - start) % _MINUTES_PER_DAY
    if span == 0:
        raise ValueError("起床と就寝が同じ時刻では間隔を決められません")

    # 回数が 1 の時は起床の時刻に一回だけ飲む
    if doses_per_day == 1:
        offsets = [0]
    else:
        # 両端を含めて等間隔に並べる（小数は切り捨てて整数の分にする）
        offsets = [span * i // (doses_per_day - 1) for i in range(doses_per_day)]

    times = []
    for offset in offsets:
        minute = (start + offset) % _MINUTES_PER_DAY
        times.append("%02d:%02d" % (minute // 60, minute % 60))
    return times
