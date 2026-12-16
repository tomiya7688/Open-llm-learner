# 就寝と起床の時刻から睡眠の時間の平均を出す（U4501）。時刻の組の一覧を引数で受け取り、平均の分を返す。
# 外部への通信・現在時刻の取得・保存は行わない（入力と出力だけで動く）。
# {"責務":{"module":"就寝と起床の時刻の組から睡眠の時間（分）の平均を求める"},
#  "処理":["_parse_clock: HH:MM の文字列を 0 時 0 分からの分に変換する","sleep_average: 各組の差を日をまたぐ前提で分に直し、平均を求める"],
#  "補足":"起床が就寝より前の時刻は翌日の起床として扱う。就寝と起床が同じ時刻の組は 0 分か 24 時間か判断できないので拒否する。"}
import re

_CLOCK_PATTERN = re.compile(r"^\d{2}:\d{2}$")
_MINUTES_PER_DAY = 24 * 60


# {"責務":{"_parse_clock":"HH:MM の文字列を 0 時 0 分からの分に変換し、形式や範囲が不正なら拒否する"},
#  "処理":["文字列が HH:MM の形か確かめる","時が 0〜23、分が 0〜59 か確かめる","時を 60 倍して分を足す"],
#  "引数":{"text":"HH:MM の文字列"},
#  "戻り値":{"minutes":"0 時 0 分からの分（整数）"},
#  "エラー":"文字列でない、形式が違う、または範囲外の時刻の時は ValueError"}
def _parse_clock(text):
    # 文字列でない値や形式の違う値は、推測せずに拒否する
    if not isinstance(text, str) or not _CLOCK_PATTERN.match(text):
        raise ValueError("時刻は HH:MM の文字列で指定してください")
    hour = int(text[0:2])
    minute = int(text[3:5])
    # 範囲外（25 時や 60 分など）は拒否する
    if hour > 23 or minute > 59:
        raise ValueError("時刻の範囲が不正です（時は 0〜23、分は 0〜59）")
    return hour * 60 + minute


# {"責務":{"sleep_average":"就寝と起床の時刻の組の一覧から睡眠の時間（分）の平均を求める"},
#  "処理":["一覧が空でないか確かめる","各組の時刻を分に変換する","起床から就寝を引き、負なら一日分を足して差を出す","差の合計を組の数で割って平均を返す"],
#  "引数":{"pairs":"(就寝, 起床) の組の一覧。各要素は HH:MM の文字列の二つ組"},
#  "戻り値":{"平均分":"睡眠の時間の平均（分、小数を含む数値）"},
#  "エラー":"一覧が空、組が二つ組でない、時刻が不正、または就寝と起床が同じ時刻の時は ValueError"}
def sleep_average(pairs):
    # 空の一覧は平均が決まらないので拒否する
    if not pairs:
        raise ValueError("就寝と起床の組を一つ以上指定してください")

    total = 0
    for pair in pairs:
        # 組は就寝と起床の二つだけでなければならない
        if len(pair) != 2:
            raise ValueError("各要素は (就寝, 起床) の二つ組にしてください")
        bed = _parse_clock(pair[0])
        wake = _parse_clock(pair[1])
        # 起床が就寝より前なら翌日の起床として一日分を足す
        duration = wake - bed
        if duration < 0:
            duration += _MINUTES_PER_DAY
        # 同じ時刻は 0 分か 24 時間か判断できないので拒否する
        if duration == 0:
            raise ValueError("就寝と起床が同じ時刻の組は判断できません")
        total += duration

    return total / len(pairs)
