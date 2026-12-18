# 判断: 待ち秒数は 0 以上の int のみ受け付ける。60 秒以上は分に切り捨てて表示する。負の値は ValueError、bool を含む型違いは TypeError とする。


# {"責務": "キューの待ち秒数を日本語の一行にする", "処理": "seconds が 0 以上の int であることを確認し、60 秒未満は「待ち N秒」、それ以上は分に切り捨てて「待ち N分」にする", "引数": {"seconds": "待ち秒数。0 以上の int（bool 不可）"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "seconds が int でない、または bool である", "ValueError": "seconds が負である"}}
def queue_wait_text(seconds: int) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds は int で指定してください")
    # 範囲を確認する
    if seconds < 0:
        raise ValueError("seconds は 0 以上である必要があります")
    # 60 秒未満は秒、それ以上は整数除算で分（切捨て）にする
    if seconds < 60:
        return f"待ち {seconds}秒"
    return f"待ち {seconds // 60}分"
