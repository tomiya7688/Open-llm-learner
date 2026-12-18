# 判断: 純粋関数。副作用なし。

# 手順の状態として認める識別子
STATE_NAMES = ("waiting", "running", "done", "failed")


# {"責務":"手順の状態が waiting・running・done・failed のいずれかかを確かめる","処理":"str 型を確認し、認める識別子に含まれるかを調べ、含まなければ問題の一覧に入れる","引数":{"state":"手順の状態（str）"},"戻り値":{"ok":"問題がなければ true（bool）","problems":"問題の説明の一覧（list of str）"},"エラー":{"TypeError":"引数が str でない（bool を含む）"}}
def neo_agent_step_state_check(state: str) -> dict:
    # 型を先に確認する
    if not isinstance(state, str):
        raise TypeError("state は str で指定してください")
    problems = []
    # 認めていない状態は問題とする（大文字小文字も区別する）
    if state not in STATE_NAMES:
        problems.append(f"未知の手順の状態です: {state}")
    return {"ok": not problems, "problems": problems}
