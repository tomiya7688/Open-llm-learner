# 判断: 待機秒は分と余りの秒に分けて「待機 N 分 M 秒」と表示する。0 分や 0 秒も省略せず表示し、時間の単位は使わない。
# {"責務": "待機秒を日本語の待機時間の表示にする", "処理": "秒を 60 で割って分と余りの秒に分け、「待機 N 分 M 秒」の形の文字列にする", "引数": {"seconds": "待機秒（int, 0 以上）"}, "戻り値": "表示用の文字列", "エラー": {"TypeError": "seconds が int でない（bool を含む）", "ValueError": "seconds が負"}}
def idle_wait_text(seconds: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds は int で指定してください")
    # 負の待機時間は扱わない
    if seconds < 0:
        raise ValueError("seconds は 0 以上である必要があります")
    # 分と余りの秒に分けて表示する
    minutes, rest = divmod(seconds, 60)
    return f"待機 {minutes} 分 {rest} 秒"
