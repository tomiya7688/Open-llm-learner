# 判断: 検査関数のため、0〜10 の範囲外は例外にせず ok=False と problems で報告する。型違い（bool を含む）だけは TypeError にする。範囲内なら problems は空リストにする。


# 再試行回数の許容範囲（両端を含む）
_MIN_RETRY = 0
_MAX_RETRY = 10


# {"責務": "再試行の回数の型を検査する", "処理": "bool と int 以外を TypeError にする。int なら範囲の判定に進めるようにする", "引数": {"count": "検査する回数"}, "戻り値": "なし", "エラー": {"TypeError": "int でない、または bool"}}
def _check_type(count) -> None:
    # bool は int の一種だが、回数としては扱わないため先に弾く
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")


# {"責務": "再試行の回数を範囲で検査し、問題の説明を作る", "処理": "範囲外の時だけ problems に理由を1件入れる。範囲内は空のリストを返す", "引数": {"count": "型が int と確認済みの回数"}, "戻り値": "問題の説明の list（範囲内なら空）", "エラー": {}}
def _range_problems(count: int) -> list:
    # 下限と上限は別々の文にして、どちらを超えたか分かるようにする
    if count < _MIN_RETRY:
        return [f"再試行の回数は {_MIN_RETRY} 以上にしてください（指定: {count}）"]
    if count > _MAX_RETRY:
        return [f"再試行の回数は {_MAX_RETRY} 以下にしてください（指定: {count}）"]
    return []


# {"責務": "再試行の回数が 0〜10 の int かを検査する", "処理": "bool・非 int を TypeError にする。範囲外は problems に理由を入れ、範囲内は問題なしとする", "引数": {"count": "再試行の回数。0〜10 の int を想定する"}, "戻り値": "{\"ok\": 問題がなければ True, \"problems\": 問題の説明の list}", "エラー": {"TypeError": "int でない、または bool"}}
def retry_count_check(count: int) -> dict:
    # 型が違う値は範囲の判定に進めないため、先に例外にする
    _check_type(count)
    problems = _range_problems(count)
    # 問題が1件もなければ ok を True にする
    return {"ok": len(problems) == 0, "problems": problems}
