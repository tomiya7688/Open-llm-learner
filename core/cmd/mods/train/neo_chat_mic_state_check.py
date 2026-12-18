# 判断: 純粋関数。副作用なし。
"""マイクの状態が使える値かを確かめる純粋関数。"""


# {"責務":"マイクの状態が使える値かを確かめる","処理":["state の型を確かめる","off・listening・muted のいずれかなら ok にする","それ以外は問題を problems に入れる"],"引数":"state（str）","戻り値":"ok（bool）と problems（問題の文字列の list）を持つ dict","エラー":"str 以外は TypeError"}
def neo_chat_mic_state_check(state):
    # 型違いは値として扱わず拒否する
    if not isinstance(state, str):
        raise TypeError("state は str で指定してください")
    problems = []
    # 使える状態は off・listening・muted の 3 つだけ
    if state not in ("off", "listening", "muted"):
        problems.append("マイクの状態は off・listening・muted のいずれかにしてください")
    return {"ok": not problems, "problems": problems}
