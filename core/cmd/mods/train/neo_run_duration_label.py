# 判断: 純粋関数。副作用なし。
# {"責務": "開始と終了の秒から実行の所要時間を日本語の一行にする", "処理": "終了秒から開始秒を引いた差を「所要 N 秒」の形で返す", "引数": {"start_s": "開始の秒（int 0 以上）", "end_s": "終了の秒（int 0 以上、開始以上）"}, "戻り値": "表示用の一行文字列", "エラー": {"TypeError": "start_s または end_s が int でない（bool を含む）", "ValueError": "どちらかが負、または終了が開始より前"}}
def run_duration_label(start_s: int, end_s: int) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(start_s, bool) or not isinstance(start_s, int):
        raise TypeError("start_s は int で指定してください")
    if isinstance(end_s, bool) or not isinstance(end_s, int):
        raise TypeError("end_s は int で指定してください")
    # 値の範囲を確認する
    if start_s < 0 or end_s < 0:
        raise ValueError("秒は 0 以上である必要があります")
    if end_s < start_s:
        raise ValueError("終了は開始以上である必要があります")
    # 所要時間は終了から開始を引いた差にする
    return f"所要 {end_s - start_s} 秒"
