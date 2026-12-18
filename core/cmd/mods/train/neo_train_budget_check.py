# 判断: 純粋関数。副作用なし。
# 学習の上限時間（時間）が 0.0 より大きく 720.0 以下か検査する（U9415）。
# 外部への通信・ファイルの読み書き・時刻の取得は行わない。

import math

_MIN_HOURS = 0.0
_MAX_HOURS = 720.0


# {"責務":"学習の上限時間が 0.0 より大きく 720.0 以下か検査する","処理":["値が数値（int または float、bool を除く）かを確かめる","範囲の外や有限でない値は problems に入れる"],"引数":{"hours":"学習の上限時間（float、時間）"},"戻り値":{"ok":"問題がなければ true","problems":"問題の説明の一覧"},"エラー":"hours が数値でない（bool を含む）時は TypeError"}
def neo_train_budget_check(hours):
    # bool は数値として扱わず拒否する
    if isinstance(hours, bool) or not isinstance(hours, (int, float)):
        raise TypeError("学習の上限時間は数値（時間）で指定してください")
    problems = []
    # NaN や無限大は比較が成り立たないので範囲外として記録する
    if isinstance(hours, float) and not math.isfinite(hours):
        problems.append("学習の上限時間は 0.0 より大きく 720.0 以下の有限な値にしてください")
    # 範囲の外の値は問題として記録する
    elif not (_MIN_HOURS < hours <= _MAX_HOURS):
        problems.append("学習の上限時間は 0.0 より大きく 720.0 以下にしてください")
    return {"ok": not problems, "problems": problems}
