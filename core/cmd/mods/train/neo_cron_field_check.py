# 判断: cron の式は空白で区切った項目数が 5 かだけを確認する。各項目の値の範囲や記号は検査しない。型違いは TypeError とする。


# {"責務": "cron の式が 5 項目の形になっているかを確認する", "処理": "str.split で空白区切りの項目を数え、項目数が 5 なら ok とする", "引数": {"expression": "cron の式。空白区切りの文字列"}, "戻り値": "ok（bool）と problems（問題の一覧 list）を持つ辞書", "エラー": {"TypeError": "expression が str でない"}}
def neo_cron_field_check(expression: str) -> dict:
    # 型を先に確認する
    if not isinstance(expression, str):
        raise TypeError("expression は str で指定してください")
    # 前後の空白や連続した空白は区切りとして無視される
    fields = expression.split()
    problems = []
    # 項目数が 5 でなければ問題として記録する
    if len(fields) != 5:
        problems.append(f"項目数が 5 ではありません（{len(fields)} 項目）")
    return {"ok": len(problems) == 0, "problems": problems}
