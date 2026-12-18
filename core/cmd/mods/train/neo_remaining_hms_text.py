# 判断: 時・分・秒への分解は divmod で行い、時は桁数を制限せず、分と秒は必ず 2 桁で表示する。
# {"責務": "残り秒数を「残り H:MM:SS」の一行にする", "処理": "秒数の型と範囲を確認し、時・分・秒に分解して表示用の文字列にする", "引数": {"seconds": "残り秒数。0 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "seconds が int でない、または bool である", "ValueError": "seconds が負である"}}
def neo_remaining_hms_text(seconds: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds は int で指定してください")
    # 負の秒数は表示できないので拒否する
    if seconds < 0:
        raise ValueError("seconds は 0 以上である必要があります")
    # 1 時間 = 3600 秒、1 分 = 60 秒で順に分解する
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    return f"残り {hours}:{minutes:02d}:{secs:02d}"
