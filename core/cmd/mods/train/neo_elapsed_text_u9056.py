# 判断: 純粋関数。副作用なし。経過の秒を「HH:MM:SS」にする。


# {"責務": "経過の秒数を HH:MM:SS 形式の文字列にする", "処理": "bool と非 int を TypeError で弾き、負の値を ValueError で弾く。時・分・秒に分け、2 桁ずつゼロ埋めする。時が 100 以上でもそのまま表示する", "引数": {"seconds": "経過の秒（int、0 以上）"}, "戻り値": "HH:MM:SS 形式の文字列（str）", "エラー": {"TypeError": "seconds が int でない（bool を含む）", "ValueError": "seconds が負の値"}}
def neo_elapsed_text_u9056(seconds: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds は int で指定してください")
    # 負の経過時間は表示できないので拒否する
    if seconds < 0:
        raise ValueError("seconds は 0 以上で指定してください")
    # 時・分・秒に分けて、それぞれ 2 桁でゼロ埋めする
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"
