# 駐車料金の計算（U4408）。入庫と出庫の時刻（HH:MM）と料金表から、料金（円）を求める純粋な関数。
# 区切りの分ごとに料金を足し、上限額で止める。日をまたぐ時は翌日として計算する。
# 外部には接続せず、標準ライブラリだけを使う。不正な入力は ValueError で止める。
import re

# 時刻の書式。時は 00〜23、分は 00〜59 の二桁。
_TIME_PATTERN = re.compile(r"^([01][0-9]|2[0-3]):([0-5][0-9])$")
# 料金表に必要な項目。過不足があれば ValueError にする。
_RATE_KEYS = ("block_minutes", "block_fee", "max_fee")


# {"責務":"HH:MM の時刻を、0 時からの分数にする",
#  "処理":["書式（HH:MM、時 00〜23、分 00〜59）を正規表現で確かめる","時と分を分数にして足す"],
#  "引数":{"name":"項目名（エラー文に使う）","text":"HH:MM の時刻"},
#  "戻り値":{"int":"0 時からの分数"},
#  "エラー":{"ValueError":"文字列でない、または書式が正しくない場合"},
#  "副作用":{}}
def _to_minutes(name, text):
    if not isinstance(text, str):
        raise ValueError(f"{name} は HH:MM の文字列で指定してください")
    match = _TIME_PATTERN.match(text)
    if match is None:
        raise ValueError(f"{name} {text!r} は HH:MM（00:00〜23:59）で指定してください")
    return int(match.group(1)) * 60 + int(match.group(2))


# {"責務":"料金表の区切り分・区切りごとの料金・上限額が、正の整数または 0 以上の整数であることを確かめる",
#  "処理":["料金表が dict で、必要な項目だけを持つことを確かめる","各項目が bool でない整数で、下限を満たすことを確かめる","block_minutes は 1 以上、他は 0 以上とする"],
#  "引数":{"rate":"料金表（block_minutes・block_fee・max_fee の dict）"},
#  "戻り値":{"None":"検査が通った時は何も返さない"},
#  "エラー":{"ValueError":"料金表が dict でない、項目が過不足する、または値が不正な場合"},
#  "副作用":{}}
def _check_rate(rate):
    if not isinstance(rate, dict):
        raise ValueError("料金表は dict で指定してください")
    if sorted(rate.keys()) != sorted(_RATE_KEYS):
        raise ValueError(f"料金表の項目は {', '.join(_RATE_KEYS)} の三つだけで指定してください")
    for key in _RATE_KEYS:
        value = rate[key]
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"料金表の {key} は整数で指定してください")
        minimum = 1 if key == "block_minutes" else 0
        if value < minimum:
            raise ValueError(f"料金表の {key} は {minimum} 以上で指定してください")


# {"責務":"入庫から出庫までの駐車料金（円）を求める",
#  "処理":["料金表を検査する","入庫と出庫の時刻を分数にする","出庫が入庫より前なら翌日として 24 時間を足す","経過分を区切り分で割り、端数は切り上げて区切りの数にする","区切りの数に区切りごとの料金を掛け、上限額で止める"],
#  "引数":{"entry_time":"入庫の時刻（HH:MM）","exit_time":"出庫の時刻（HH:MM）","rate":"料金表（block_minutes・block_fee・max_fee の dict）"},
#  "戻り値":{"int":"駐車料金（円）"},
#  "エラー":{"ValueError":"時刻の書式が正しくない、または料金表が不正な場合"},
#  "副作用":{},
#  "補足":"入庫と出庫が同じ時刻なら 0 円とする。24 時間を超える駐車は、この関数の対象外とする"}
def parking_charge(entry_time, exit_time, rate):
    _check_rate(rate)
    start = _to_minutes("入庫の時刻", entry_time)
    end = _to_minutes("出庫の時刻", exit_time)
    if end < start:
        # 日をまたぐ時は翌日の出庫として数える
        end += 24 * 60
    duration = end - start
    # 端数の分は一つの区切りとして切り上げる
    blocks = -(-duration // rate["block_minutes"])
    fee = blocks * rate["block_fee"]
    return min(fee, rate["max_fee"])
