# 判断: 状態は文字列の running、paused、stopped だけを受け付ける。大文字や前後の空白は別物として ValueError にする。
# 変換表は関数の外に一つだけ持つ。


# 実行状態から日本語の表示名への変換表
_STATE_LABELS = {"running": "実行中", "paused": "一時停止", "stopped": "停止"}


# {"責務": "実行状態を日本語の表示名にする", "処理": "state が文字列であることを確かめ、変換表で「実行中」「一時停止」「停止」のいずれかに変換する", "引数": {"state": "実行状態。running、paused、stopped のいずれかの文字列"}, "戻り値": "日本語の表示名の文字列", "エラー": {"TypeError": "state が文字列でない", "ValueError": "state が running、paused、stopped のどれでもない"}}
def neo_run_state_label(state: str) -> str:
    # 型を先に確認する
    if not isinstance(state, str):
        raise TypeError("state は文字列で指定してください")
    # 変換表にない値は拒否する
    if state not in _STATE_LABELS:
        raise ValueError("state は running、paused、stopped のいずれかで指定してください")
    return _STATE_LABELS[state]
