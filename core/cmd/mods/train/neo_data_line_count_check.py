# 判断: 純粋関数。副作用なし。
# データの行数（int）が 0 以上 10000000 以下か検査する（U9342）。
# 外部への通信・時刻の取得・保存は行わない。

_MIN_LINES = 0
_MAX_LINES = 10000000


# {"責務":"データの行数が 0 以上 10000000 以下か検査する","処理":["n が int（bool を除く）かを確かめる","範囲の外なら problems に入れる"],"引数":{"n":"データの行数（int）"},"戻り値":{"ok":"問題がなければ true","problems":"問題の説明の一覧"},"エラー":"n が int でない時（bool を含む）は TypeError"}
def neo_data_line_count_check(n):
    # bool は int の一種だが、行数としては扱わず拒否する
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("行数は int で指定してください")
    problems = []
    # 範囲の外の値は問題として記録する
    if n < _MIN_LINES or n > _MAX_LINES:
        problems.append("行数は 0 以上 10000000 以下にしてください")
    return {"ok": not problems, "problems": problems}
