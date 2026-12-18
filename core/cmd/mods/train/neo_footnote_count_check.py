# 判断: 純粋関数。副作用なし。
# 補足の件数が上限以下かを確かめ、{"ok", "problems"} の辞書で返す（U9073）。


# {"責務":"整数の引数の型と下限を確かめる","処理":["bool を含む非 int を拒否する","下限未満を拒否する"],"引数":{"value":"確かめる値","name":"引数名（文言用）","minimum":"下限（int）"},"戻り値":"なし","エラー":"非 int または bool は TypeError。下限未満は ValueError"}
def _check_int(value, name, minimum):
    # bool は int の仲間だが、件数や上限としては扱わない
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} は int で指定してください")
    if value < minimum:
        raise ValueError(f"{name} は {minimum} 以上にしてください")


# {"責務":"補足の件数が上限以下かを確かめる","処理":["件数と上限の型と範囲を確かめる","件数が上限を超えたら問題を一つ付ける","ok と問題の一覧を返す"],"引数":{"count":"補足の件数（int 0 以上）","limit":"上限（int 1 以上）"},"戻り値":{"ok":"上限以下なら true","problems":"問題の文のリスト"},"エラー":"型が違う、または bool の時は TypeError。件数が 0 未満、上限が 1 未満の時は ValueError"}
def neo_footnote_count_check(count, limit):
    _check_int(count, "count", 0)
    _check_int(limit, "limit", 1)
    problems = []
    # 上限を超えた時だけ問題にする（上限と同じ数は許す）
    if count > limit:
        problems.append("補足が多すぎる")
    return {"ok": not problems, "problems": problems}
