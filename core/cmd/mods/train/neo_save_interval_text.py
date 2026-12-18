# 判断: 保存間隔は 1 以上の整数だけを受け付け、範囲外は ValueError、型違い（bool を含む）は TypeError とする。


# {"責務": "保存間隔を表示用の日本語の一行にする", "処理": "interval の型と範囲を確認し、「N ステップごとに保存」の形の文字列を作る", "引数": {"interval": "保存間隔（ステップ数）。1 以上の int"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "interval が int でない（bool を含む）", "ValueError": "interval が 1 未満"}}
def neo_save_interval_text(interval: int) -> str:
    # 型を先に確認する（bool は整数として扱わない）
    if isinstance(interval, bool) or not isinstance(interval, int):
        raise TypeError("interval は int で指定してください")
    # 範囲を確認する（保存間隔は 1 ステップ以上）
    if interval < 1:
        raise ValueError("interval は 1 以上である必要があります")
    return f"{interval} ステップごとに保存"
