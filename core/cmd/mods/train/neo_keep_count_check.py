# 判断: 保持数は 1〜100 の int。0 は全件削除になるため無効とする。範囲外は例外にせず problems で返す。bool を含む int 以外は TypeError とする。
# {"責務": "チェックポイントの保持数が 1〜100 の範囲にあるかを検査する", "処理": "型を確認し、範囲外なら problems に問題文を一つ入れる", "引数": {"count": "保持するチェックポイントの数。int"}, "戻り値": "ok（問題が無い時 True）と problems（問題文のリスト）を持つ dict", "エラー": {"TypeError": "count が int でない（bool を含む）"}}
def keep_count_check(count: int) -> dict:
    # 型を先に確認する。True を 1 件として扱うと意図しない保持数になるため
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    problems = []
    # 下限は 1 とする。0 にすると保存済みのチェックポイントを全て消す設定になるため
    # 上限は 100 とし、ディスク容量を使い切る設定を防ぐ
    if not 1 <= count <= 100:
        problems.append("保持数は 1 以上 100 以下で指定してください")
    # 問題が無ければ ok、あれば問題文を返す
    return {"ok": not problems, "problems": problems}
