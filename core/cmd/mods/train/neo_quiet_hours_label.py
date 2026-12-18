# 判断: 時間帯は [開始, 終了) の半開区間とする。開始が終了より大きい場合は日をまたぐ区間として扱う。開始と終了が同じ場合は空の区間（常に「通常」）とする。整数でない・bool は TypeError、0〜23 の範囲外は ValueError とする。
# {"責務": "現在時刻が静かな時間の中かを日本語で返す", "処理": "開始・終了・現在時刻を確認し、現在時刻が [開始, 終了) に入れば「静かな時間」、外なら「通常」を返す。開始が終了より大きい場合は日またぎとして扱う", "引数": {"start_hour": "静かな時間の開始（時）。0〜23 の int", "end_hour": "静かな時間の終了（時）。0〜23 の int", "now_hour": "現在時刻（時）。0〜23 の int"}, "戻り値": "「静かな時間」または「通常」", "エラー": {"TypeError": "いずれかが int でない（bool を含む）", "ValueError": "いずれかが 0〜23 の範囲外"}}
def neo_quiet_hours_label(start_hour: int, end_hour: int, now_hour: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    for name, value in (("start_hour", start_hour), ("end_hour", end_hour), ("now_hour", now_hour)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
    # 値の範囲を確認する
    for name, value in (("start_hour", start_hour), ("end_hour", end_hour), ("now_hour", now_hour)):
        if value < 0 or value > 23:
            raise ValueError(f"{name} は 0〜23 である必要があります")
    # 開始と終了が同じなら空の区間
    if start_hour == end_hour:
        return "通常"
    # 日をまたがない区間と、日をまたぐ区間で判定を分ける
    if start_hour < end_hour:
        inside = start_hour <= now_hour < end_hour
    else:
        inside = now_hour >= start_hour or now_hour < end_hour
    return "静かな時間" if inside else "通常"
