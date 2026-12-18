# 判断: 時は 2 桁以上（100 時間を超えても桁を崩さない）、分と秒は常に 2 桁で表示する。負の秒と型違い（bool を含む）は拒否する。
# {"責務": "経過時間を H:MM:SS の形の文字列にする", "処理": "秒を時・分・秒に分け、時を 2 桁以上、分と秒を 2 桁で整形する", "引数": {"seconds": "経過秒。0 以上の int"}, "戻り値": "「HH:MM:SS」の形の文字列", "エラー": {"TypeError": "seconds が int でない（bool を含む）", "ValueError": "seconds が負"}}
def neo_elapsed_text(seconds: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds は int で指定してください")
    # 値の範囲を確認する
    if seconds < 0:
        raise ValueError("seconds は 0 以上である必要があります")
    # 時・分・秒に分ける
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    # 時は 2 桁以上、分と秒は 2 桁で揃える
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"
