# 判断: 冷却秒数は 0〜3600 の int。0 は「冷却なし」として有効とする。範囲外は例外にせず problems で返す。bool を含む int 以外は TypeError とする。
# {"責務": "冷却秒数が 0〜3600 の範囲にあるかを検査する", "処理": "型を確認し、範囲外なら problems に問題文を一つ入れる", "引数": {"seconds": "冷却秒数。int"}, "戻り値": "ok（問題が無い時 True）と problems（問題文のリスト）を持つ dict", "エラー": {"TypeError": "seconds が int でない（bool を含む）"}}
def cooldown_check(seconds: int) -> dict:
    # 型を先に確認する。True を 1 秒として扱わないため
    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds は int で指定してください")
    problems = []
    # 上限は 1 時間（3600 秒）にする。これより長い冷却は学習の待ち時間を不必要に伸ばすため
    # 下限は 0 とし、0 を「冷却なし」の正当な値として扱う
    if not 0 <= seconds <= 3600:
        problems.append("冷却秒数は 0 以上 3600 以下で指定してください")
    # 問題が無ければ ok、あれば問題文を返す
    return {"ok": not problems, "problems": problems}
