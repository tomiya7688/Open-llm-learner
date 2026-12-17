# 判断: 時は 0〜23、分は 0〜59 の int だけを受け付ける。範囲外は ValueError、bool を含む int 以外は TypeError とする。秒は扱わず、未指定は引数必須のため TypeError の対象外（呼び出しエラー）とする。
# {"責務": "時と分から HH:MM 形式の時刻文字列を作る", "処理": "時と分の型を確認し、範囲を確認してから 0 埋めの 2 桁で連結する", "引数": {"hour": "時。0〜23 の int", "minute": "分。0〜59 の int"}, "戻り値": "「09:05」のような HH:MM 形式の文字列", "エラー": {"TypeError": "hour または minute が int でない（bool を含む）", "ValueError": "hour が 0〜23 の外、または minute が 0〜59 の外"}}
def clock_text(hour: int, minute: int) -> str:
    # 型を先に確認する。bool は int の派生だが、時刻の値としては意味がないので拒否する
    if isinstance(hour, bool) or not isinstance(hour, int):
        raise TypeError("hour は int で指定してください")
    if isinstance(minute, bool) or not isinstance(minute, int):
        raise TypeError("minute は int で指定してください")
    # 範囲を確認する。24 時や 60 分を通すと「24:00」のような存在しない時刻を表示してしまうため
    if not 0 <= hour <= 23:
        raise ValueError("hour は 0 以上 23 以下で指定してください")
    if not 0 <= minute <= 59:
        raise ValueError("minute は 0 以上 59 以下で指定してください")
    # 1 桁の値も必ず 2 桁に 0 埋めし、表示の幅をそろえる
    return f"{hour:02d}:{minute:02d}"
