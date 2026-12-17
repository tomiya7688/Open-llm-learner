# 判断: トークンの値は受け取らず、状態の str（set または unset）だけを表示用の文字列にする。未知の状態は ValueError にする。
_LABELS = {"set": "設定済み（****）", "unset": "未設定"}


# {"責務": "トークンの設定状態を伏せ字つきの日本語表示にする", "処理": "set は「設定済み（****）」、unset は「未設定」へ対応づける。トークンの値そのものは扱わない", "引数": {"state": "状態。set または unset の str"}, "戻り値": "表示用の文字列", "エラー": {"TypeError": "state が str でない（bool を含む）", "ValueError": "state が set・unset 以外"}}
def neo_token_hidden_text(state: str) -> str:
    # 型を先に確認する（int や bool は状態として扱わない）
    if isinstance(state, bool) or not isinstance(state, str):
        raise TypeError("state は str で指定してください")
    # 未知の状態は表示せず拒否する
    if state not in _LABELS:
        raise ValueError("state は set か unset のいずれかです")
    return _LABELS[state]
