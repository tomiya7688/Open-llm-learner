# neo_window_next.py: 現在時刻から、次の実行枠の開始までの分数を求める。純粋関数のみで、時計の読み取りは行わない。
# 判断: 枠の開始は start_hour:00 とみなし、それが現在時刻より後なら当日、同時刻を含めて以前なら翌日とする（同時刻は 1440 分）。hour は 0〜23、minute は 0〜59、start_hour は 0〜23 の外は ValueError。bool は整数として扱わず TypeError とする。

_DAY_MINUTES = 24 * 60


# {"責務": "現在時刻から次の実行枠の開始までの分数を求める",
#  "処理": ["3 つの引数が bool でない int であることを確かめる", "各値が範囲内であることを確かめる", "現在時刻と開始時刻を 0 時からの分に直す", "開始が現在より後なら差を、そうでなければ 1 日分を足した差を返す"],
#  "引数": {"hour": "現在の時（0〜23）", "minute": "現在の分（0〜59）", "start_hour": "枠の開始時刻（0〜23）"},
#  "戻り値": "次の枠の開始までの分数（1 以上 1440 以下の int）",
#  "エラー": {"TypeError": "いずれかの引数が int でない（bool を含む）", "ValueError": "いずれかの引数が範囲外"}}
def minutes_until_window(hour: int, minute: int, start_hour: int) -> int:
    # 引数が bool でない int であることを確かめる
    for name, value in (("hour", hour), ("minute", minute), ("start_hour", start_hour)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int である必要があります")

    # 値が範囲内であることを確かめる
    if not 0 <= hour <= 23:
        raise ValueError("hour は 0〜23 の範囲である必要があります")
    if not 0 <= minute <= 59:
        raise ValueError("minute は 0〜59 の範囲である必要があります")
    if not 0 <= start_hour <= 23:
        raise ValueError("start_hour は 0〜23 の範囲である必要があります")

    # 0 時からの分に直して、当日か翌日かを決める
    now = hour * 60 + minute
    start = start_hour * 60
    if start > now:
        return start - now
    return start + _DAY_MINUTES - now
