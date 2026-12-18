# 判断: 純粋関数。副作用なし。
# 再開の状態（fresh・resumed・finished）が定義の中にあるかを検査する（U9414）。
# 外部への通信・ファイルの読み書き・時刻の取得は行わない。

_STATES = ("fresh", "resumed", "finished")


# {"責務":"再開の状態が fresh・resumed・finished のいずれかかを検査する","処理":["状態が str かを確かめる","定義の中になければ problems に入れる"],"引数":{"state":"再開の状態（str）"},"戻り値":{"ok":"問題がなければ true","problems":"問題の説明の一覧"},"エラー":"state が str でない時は TypeError"}
def neo_train_resume_state_check(state):
    # 文字列以外は検査の対象外として拒否する
    if not isinstance(state, str):
        raise TypeError("再開の状態は str で指定してください")
    problems = []
    # 定義にない値は問題として記録する
    if state not in _STATES:
        problems.append("再開の状態は fresh・resumed・finished のいずれかにしてください")
    return {"ok": not problems, "problems": problems}
