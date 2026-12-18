# 判断: 純粋関数。副作用なし。
# 編集の状態（none・editing・saved）が既定の三種類のどれかを検査する（U9276）。外部への通信・保存は行わない。

_EDIT_STATES = ("none", "editing", "saved")


# {"責務":"編集の状態が none・editing・saved のどれかを検査する","処理":"str か確かめ、既定の三種類以外なら problems に入れる","引数":{"state":"編集の状態（str）"},"戻り値":"ok（bool）と problems（list）を持つ dict","エラー":"str でない時は TypeError","補足":"problems は空か、検査で見つかった説明文の一覧になる"}
def neo_chat_edit_state_check(state):
    # 型が str でなければ拒否する
    if not isinstance(state, str):
        raise TypeError("編集の状態は str で指定してください")
    problems = []
    if state not in _EDIT_STATES:
        problems.append("編集の状態が none・editing・saved のどれでもありません")
    return {"ok": not problems, "problems": problems}
