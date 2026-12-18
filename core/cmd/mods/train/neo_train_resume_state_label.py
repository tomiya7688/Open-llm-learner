# 判断: 純粋関数。副作用なし。
# 再開の状態（fresh・resumed・finished）を表示名に変える（U9413）。
# 外部への通信・ファイルの読み書き・時刻の取得は行わない。

_LABELS = {
    "fresh": "新規開始",
    "resumed": "途中から再開",
    "finished": "完了済み",
}


# {"責務":"再開の状態を表示名に変える","処理":["状態が str かを確かめる","fresh・resumed・finished の表示名を返す","それ以外の値は ValueError にする"],"引数":{"state":"再開の状態（str: fresh・resumed・finished）"},"戻り値":"表示名の文字列","エラー":{"TypeError":"state が str でない","ValueError":"state が fresh・resumed・finished のどれでもない"}}
def neo_train_resume_state_label(state):
    # 型を先に確かめる（文字列以外は受け付けない）
    if not isinstance(state, str):
        raise TypeError("再開の状態は str で指定してください")
    # 定義にない値は表示名を作れないので拒否する
    if state not in _LABELS:
        raise ValueError("再開の状態は fresh・resumed・finished のいずれかにしてください")
    return _LABELS[state]
