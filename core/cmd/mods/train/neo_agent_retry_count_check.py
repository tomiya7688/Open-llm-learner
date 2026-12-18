# 判断: 純粋関数。副作用なし。
# 再試行の回数が 0 以上 5 以下か検査する（U9254）。
# 外部への通信・時刻の取得・保存は行わない。

_MIN_COUNT = 0
_MAX_COUNT = 5


# {"責務":"再試行の回数が 0 以上 5 以下か検査する","処理":["count が int（bool を除く）かを確かめる","範囲の外なら problems に入れる"],"引数":{"count":"再試行の回数（int）"},"戻り値":{"ok":"問題がなければ true","problems":"問題の説明の一覧"},"エラー":"count が int でない時（bool を含む）は TypeError"}
def neo_agent_retry_count_check(count):
    # bool は int の一種だが、回数としては扱わず拒否する
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("再試行の回数は int で指定してください")
    problems = []
    # 範囲の外の値は問題として記録する
    if count < _MIN_COUNT or count > _MAX_COUNT:
        problems.append("再試行の回数は 0 以上 5 以下にしてください")
    return {"ok": not problems, "problems": problems}
