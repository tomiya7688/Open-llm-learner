# 判断: 純粋関数。副作用なし。
# {"責務": "現在時が時間帯の中に入るかを判定する", "処理": "開始以上・終了未満に入るかを見る。終了が開始より小さい時は日をまたぐとして、開始以上または終了未満で判定する。開始と終了が同じ時間帯は空なので False", "引数": {"hour": "現在時。0〜23 の int（bool は不可）", "start_hour": "時間帯の開始時。0〜23 の int（bool は不可）", "end_hour": "時間帯の終了時。0〜23 の int（bool は不可）"}, "戻り値": "時間帯に入るなら True、入らないなら False の bool", "エラー": {"TypeError": "いずれかの引数が int でない（bool を含む）", "ValueError": "いずれかの引数が 0〜23 の範囲外"}}
def neo_hour_in_window_check(hour: int, start_hour: int, end_hour: int) -> bool:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(hour, bool) or not isinstance(hour, int):
        raise TypeError("hour は int で指定してください")
    if isinstance(start_hour, bool) or not isinstance(start_hour, int):
        raise TypeError("start_hour は int で指定してください")
    if isinstance(end_hour, bool) or not isinstance(end_hour, int):
        raise TypeError("end_hour は int で指定してください")
    # 時刻は 0〜23 の範囲に限る
    if not 0 <= hour <= 23:
        raise ValueError("hour は 0〜23 である必要があります")
    if not 0 <= start_hour <= 23:
        raise ValueError("start_hour は 0〜23 である必要があります")
    if not 0 <= end_hour <= 23:
        raise ValueError("end_hour は 0〜23 である必要があります")
    # 開始と終了が同じ時間帯は空なので、どの時刻も入らない
    if start_hour == end_hour:
        return False
    # 日をまたがない時間帯は、開始以上かつ終了未満で判定する
    if start_hour < end_hour:
        return start_hour <= hour < end_hour
    # 終了が開始より小さい時は日をまたぐので、開始以上または終了未満で判定する
    return hour >= start_hour or hour < end_hour
