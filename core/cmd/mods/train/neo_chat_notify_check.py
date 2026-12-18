# 判断: 純粋関数。副作用なし。
"""通知の設定が使える値かを確かめる純粋関数。"""


# {"責務":"通知の設定が使える値かを確かめる","処理":["setting の型を確かめる","all・mentions・none のいずれかなら ok にする","それ以外は問題を problems に入れる"],"引数":"setting（str）","戻り値":"ok（bool）と problems（問題の文字列の list）を持つ dict","エラー":"str 以外は TypeError"}
def neo_chat_notify_check(setting):
    # 型違いは値として扱わず拒否する
    if not isinstance(setting, str):
        raise TypeError("setting は str で指定してください")
    problems = []
    # 使える設定は all・mentions・none の 3 つだけ
    if setting not in ("all", "mentions", "none"):
        problems.append("通知の設定は all・mentions・none のいずれかにしてください")
    return {"ok": not problems, "problems": problems}
