# 判断: 純粋関数。副作用なし。
# 記録の間隔（int、手数）が 1 以上 100000 以下か検査する（U9405）。
# 外部への通信・時刻の取得・保存は行わない。

_MIN_EVERY = 1
_MAX_EVERY = 100000


# {"責務":"記録の間隔（手数）が 1 以上 100000 以下か検査する","処理":["値が int（bool を除く）かを確かめる","範囲の外なら problems に入れる"],"引数":{"every":"記録の間隔（int、手数）"},"戻り値":{"ok":"問題がなければ true","problems":"問題の説明の一覧"},"エラー":"int でない時（bool を含む）は TypeError"}
def neo_train_log_every_check(every):
    # bool は int の一種だが、間隔としては扱わず拒否する
    if isinstance(every, bool) or not isinstance(every, int):
        raise TypeError("記録の間隔は int（手数）で指定してください")
    problems = []
    # 範囲の外の値は問題として記録する
    if every < _MIN_EVERY or every > _MAX_EVERY:
        problems.append("記録の間隔は 1 以上 100000 以下の手数にしてください")
    return {"ok": not problems, "problems": problems}
