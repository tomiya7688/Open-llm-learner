# 判断: 純粋関数。副作用なし。

# 生成の状態として仕様で許される値
_VALID_STOP_STATES = ("idle", "running", "stopping")


# {"責務": "生成の状態が仕様内かを検査する", "処理": "型を検査し、idle・running・stopping のどれかなら ok、それ以外は problems に理由を入れる", "引数": {"state": "生成の状態（str）"}, "戻り値": "ok（bool）と problems（list）を持つ辞書", "エラー": {"TypeError": "state が str でない"}}
def neo_chat_stop_state_check(state: str) -> dict:
    # 文字列以外は検査の対象外なので型エラーにする
    if not isinstance(state, str):
        raise TypeError("生成の状態は str で指定してください")
    # 仕様外の値は問題として集める
    problems = []
    if state not in _VALID_STOP_STATES:
        problems.append("生成の状態は idle・running・stopping のどれかにしてください")
    return {"ok": not problems, "problems": problems}
