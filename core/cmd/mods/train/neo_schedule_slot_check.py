# 判断: 時間帯の開始と終了は 0〜23 の int だけを受け付ける。範囲外は ValueError、型違い（bool を含む）は TypeError とする。開始と終了が同じ場合は不正として problems に載せる。


# {"責務": "時間帯の開始と終了が有効かを検査する", "処理": "両方の型と範囲を確認し、同じ時刻なら problems に理由を入れて ok を false にする。異なれば ok を true にする", "引数": {"start": "開始時刻（時）。0〜23 の int", "end": "終了時刻（時）。0〜23 の int"}, "戻り値": "{ok: bool, problems: list[str]} の辞書", "エラー": {"TypeError": "start または end が int でない（bool を含む）", "ValueError": "start または end が 0〜23 の範囲外"}}
def neo_schedule_slot_check(start: int, end: int) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    for name, value in (("start", start), ("end", end)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} は int で指定してください")
    # 範囲を確認する
    for name, value in (("start", start), ("end", end)):
        if value < 0 or value > 23:
            raise ValueError(f"{name} は 0〜23 である必要があります")
    # 開始と終了が同じ時刻なら時間帯として成立しないため不正にする
    if start == end:
        return {"ok": False, "problems": ["開始と終了が同じ"]}
    return {"ok": True, "problems": []}
