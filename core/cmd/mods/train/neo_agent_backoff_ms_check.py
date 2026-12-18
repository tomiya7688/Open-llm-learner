# 判断: 純粋関数。副作用なし。
# 待ち時間（ミリ秒）が 0 以上 60000 以下か検査する（U9255）。
# 外部への通信・時刻の取得・保存は行わない。

_MIN_MS = 0
_MAX_MS = 60000


# {"責務":"待ち時間（ミリ秒）が 0 以上 60000 以下か検査する","処理":["ms が int（bool を除く）かを確かめる","範囲の外なら problems に入れる"],"引数":{"ms":"待ち時間（int、ミリ秒）"},"戻り値":{"ok":"問題がなければ true","problems":"問題の説明の一覧"},"エラー":"ms が int でない時（bool を含む）は TypeError"}
def neo_agent_backoff_ms_check(ms):
    # bool は int の一種だが、待ち時間としては扱わず拒否する
    if isinstance(ms, bool) or not isinstance(ms, int):
        raise TypeError("待ち時間は int（ミリ秒）で指定してください")
    problems = []
    # 範囲の外の値は問題として記録する
    if ms < _MIN_MS or ms > _MAX_MS:
        problems.append("待ち時間は 0 以上 60000 以下のミリ秒にしてください")
    return {"ok": not problems, "problems": problems}
