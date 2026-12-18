# 判断: 純粋関数。副作用なし。
# {"責務": "待機の時間帯が有効かを検査する", "処理": "開始時と終了時が同じなら problems に「時間帯が空」を入れ、それ以外は problems を空にして ok にする", "引数": {"start_hour": "開始時。0〜23 の int（bool は不可）", "end_hour": "終了時。0〜23 の int（bool は不可）"}, "戻り値": "ok（bool）と problems（問題文のリスト）を持つ dict", "エラー": {"TypeError": "start_hour または end_hour が int でない（bool を含む）", "ValueError": "start_hour または end_hour が 0〜23 の範囲外"}}
def neo_idle_window_check(start_hour: int, end_hour: int) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(start_hour, bool) or not isinstance(start_hour, int):
        raise TypeError("start_hour は int で指定してください")
    if isinstance(end_hour, bool) or not isinstance(end_hour, int):
        raise TypeError("end_hour は int で指定してください")
    # 時刻は 0〜23 の範囲に限る
    if not 0 <= start_hour <= 23:
        raise ValueError("start_hour は 0〜23 である必要があります")
    if not 0 <= end_hour <= 23:
        raise ValueError("end_hour は 0〜23 である必要があります")
    # 開始と終了が同じ時間帯は空なので問題にする
    if start_hour == end_hour:
        return {"ok": False, "problems": ["時間帯が空"]}
    return {"ok": True, "problems": []}
