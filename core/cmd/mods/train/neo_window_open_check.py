# 判断: 日をまたぐ時間帯は「開始以上 または 終了未満」で判定する。開始と終了が同じ場合は空の時間帯として False とする。
# {"責務": "現在時が学習の実行時間帯の中にあるかを判定する", "処理": "開始が終了以下なら 開始 ≦ 現在 < 終了、開始が終了より大きければ（日をまたぐ）現在 ≧ 開始 または 現在 < 終了で判定する", "引数": {"now_hour": "現在時（int, 0〜23）", "start_hour": "開始時（int, 0〜23）", "end_hour": "終了時（int, 0〜23）"}, "戻り値": "時間帯の中なら True、外なら False（bool）", "エラー": {"TypeError": "いずれかが int でない（bool を含む）", "ValueError": "いずれかが 0〜23 の範囲外"}}
def window_open_check(now_hour: int, start_hour: int, end_hour: int) -> bool:
    # 型を先に確認する（bool は整数として扱わない）
    for name, value in (("now_hour", now_hour), ("start_hour", start_hour), ("end_hour", end_hour)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
    # 時刻の範囲を確認する
    for name, value in (("now_hour", now_hour), ("start_hour", start_hour), ("end_hour", end_hour)):
        if not 0 <= value <= 23:
            raise ValueError(f"{name} は 0 から 23 の範囲で指定してください")
    # 同日内の時間帯は 開始 ≦ 現在 < 終了 で判定する
    if start_hour <= end_hour:
        return start_hour <= now_hour < end_hour
    # 日をまたぐ時間帯は 現在 ≧ 開始 または 現在 < 終了 で判定する
    return now_hour >= start_hour or now_hour < end_hour
