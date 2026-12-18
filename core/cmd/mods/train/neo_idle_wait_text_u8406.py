# 判断: 待機秒数は分と秒に分け、どちらも 2 桁ゼロ埋めで表示する。分が 100 以上になっても桁を増やして全部表示する。


# {"責務": "待機秒数を「NN分NN秒」の表示文字列にする", "処理": "秒数を 60 で割って分と秒に分け、それぞれ 2 桁ゼロ埋めで並べる", "引数": {"seconds": "待機秒数。0 以上の int（bool は不可）"}, "戻り値": "例 「02分05秒」の形式の文字列", "エラー": {"TypeError": "seconds が int でない、または bool", "ValueError": "seconds が負"}}
def neo_idle_wait_text_u8406(seconds: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds は int で指定してください")
    # 負の待機時間は表示できないため拒否する
    if seconds < 0:
        raise ValueError("seconds は 0 以上である必要があります")
    # 分と秒に分けて 2 桁ゼロ埋めで整える
    minutes, rest = divmod(seconds, 60)
    return f"{minutes:02d}分{rest:02d}秒"
