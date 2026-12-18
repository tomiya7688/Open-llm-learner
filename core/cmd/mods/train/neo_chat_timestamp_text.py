# 判断: 純粋関数。副作用なし。
# 時刻（秒）を「HH:MM」の文字列に変えるモジュール（U9224）。外部への通信・I/O は行わない。

_DAY_SECONDS = 86400


# {"責務":"0 以上の秒数を「HH:MM」の文字列に変える","処理":"型と範囲を確かめ、86400 で割った余りから時と分を求めて二桁で整える","引数":"seconds: int。0 以上の秒数。86400 以上は余りで一日の中の時刻にする","戻り値":"「HH:MM」の文字列（str）","エラー":"seconds が int 以外（bool と float を含む）なら TypeError。0 未満なら ValueError","補足":"24 時間制。例えば 86400 は 00:00 になる"}
def timestamp_text(seconds):
    # bool は int の子クラスなので、先に型を厳密に見て弾く。
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds は int にしてください")
    if seconds < 0:
        raise ValueError("seconds は 0 以上にしてください")
    # 一日を超えた分は、86400 秒で割った余りで時刻にする。
    rest = seconds % _DAY_SECONDS
    hours = rest // 3600
    minutes = (rest % 3600) // 60
    return f"{hours:02d}:{minutes:02d}"
