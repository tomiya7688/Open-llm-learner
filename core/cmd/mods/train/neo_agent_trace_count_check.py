# 判断: 純粋関数。副作用なし。
# {"責務":"記録の件数が 0 以上 10000 以下かを検査する","処理":"型を検査し、範囲外の件数を problems に入れる","引数":{"count":"記録の件数（int）"},"戻り値":"ok と problems を持つ辞書","エラー":{"TypeError":"count が int でない（bool を含む）"}}

# 記録の件数の下限
_MIN_COUNT = 0
# 記録の件数の上限
_MAX_COUNT = 10000


# {"責務":"整数かどうかを判定する（bool は int として扱わない）","処理":"int 型で、かつ bool でないかを返す","引数":{"value":"判定する値"},"戻り値":"int（bool 以外）なら True","エラー":"なし"}
def _is_plain_int(value):
    # bool は int の一種だが、件数としては拒否する
    return isinstance(value, int) and not isinstance(value, bool)


# {"責務":"記録の件数が 0 以上 10000 以下かを検査する","処理":"型を検査し、範囲外なら problems に文言を入れる","引数":{"count":"記録の件数（int）"},"戻り値":{"ok":"範囲内なら True","problems":"問題の文言のリスト"},"エラー":{"TypeError":"int でない"}}
def neo_agent_trace_count_check(count):
    # 型が違えば TypeError にする
    if not _is_plain_int(count):
        raise TypeError("count は int である必要があります")
    problems = []
    # 下限を下回る件数は問題にする
    if count < _MIN_COUNT:
        problems.append("記録の件数が 0 未満です")
    # 上限を超える件数は問題にする
    if count > _MAX_COUNT:
        problems.append("記録の件数が 10000 件を超えています")
    return {"ok": len(problems) == 0, "problems": problems}
