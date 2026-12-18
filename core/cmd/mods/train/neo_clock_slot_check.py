# 判断: 時と分は int（bool 不可）のみ受け付ける。範囲外は ValueError とし、範囲内は 0 埋めの HH:MM にする。


# {"責務": "時と分を HH:MM の文字列にする", "処理": "hour が 0〜23、minute が 0〜59 の int であることを確認し、2 桁の 0 埋めで「HH:MM」にする", "引数": {"hour": "時。0〜23 の int（bool 不可）", "minute": "分。0〜59 の int（bool 不可）"}, "戻り値": "HH:MM 形式の文字列", "エラー": {"TypeError": "hour または minute が int でない、または bool である", "ValueError": "hour または minute が範囲外である"}}
def clock_slot_text(hour: int, minute: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(hour, bool) or not isinstance(hour, int):
        raise TypeError("hour は int で指定してください")
    if isinstance(minute, bool) or not isinstance(minute, int):
        raise TypeError("minute は int で指定してください")
    # 範囲を確認する
    if not 0 <= hour <= 23:
        raise ValueError("hour は 0〜23 にしてください")
    if not 0 <= minute <= 59:
        raise ValueError("minute は 0〜59 にしてください")
    # 2 桁の 0 埋めで HH:MM にする
    return f"{hour:02d}:{minute:02d}"
