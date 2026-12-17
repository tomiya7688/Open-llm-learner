# 判断: seconds は int のみ受け付ける。None・float・str・bool は TypeError、負の値は ValueError。境界の 60・3600・86400 秒ちょうどは、それぞれ次の単位（1 分・1 時間・1 日）に含める。
MINUTE_SEC = 60
HOUR_SEC = 3600
DAY_SEC = 86400


# {"責務": "経過秒数を日本語の相対時刻（たった今・○分前・○時間前・○日前）にする", "処理": "秒数を 60 秒未満・3600 秒未満・86400 秒未満・それ以上に分け、該当する単位で切り捨てた数を付けて返す", "引数": {"seconds": "経過秒数。0 以上の int（bool は不可）"}, "戻り値": "相対時刻の日本語文字列", "エラー": {"TypeError": "seconds が int でない（bool を含む）", "ValueError": "seconds が負"}}
def time_ago_text(seconds: int) -> str:
    # 型を先に確認する（bool は int の一種なので、別に弾かないと 1 や 0 として通ってしまう）
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds は int で指定してください")
    # 負の経過時間は意味を持たないので拒否する（未来の時刻を「前」と表示しないため）
    if seconds < 0:
        raise ValueError("seconds は 0 以上である必要があります")
    # 小さい単位から順に判定する。切り捨てた数で表示するので 179 秒は「2 分前」になる
    if seconds < MINUTE_SEC:
        # 60 秒未満は細かい数を見せず「たった今」にする
        return "たった今"
    if seconds < HOUR_SEC:
        return f"{seconds // MINUTE_SEC} 分前"
    if seconds < DAY_SEC:
        return f"{seconds // HOUR_SEC} 時間前"
    # 1 日以上はすべて日数で表示する（週や月への換算はしない）
    return f"{seconds // DAY_SEC} 日前"
