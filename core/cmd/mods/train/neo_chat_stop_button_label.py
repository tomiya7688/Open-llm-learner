# 判断: 純粋関数。副作用なし。

# 停止ボタンの状態と表示文の対応
_BUTTON_LABELS = {"idle": "待機", "running": "生成中", "stopping": "停止中"}


# {"責務": "停止ボタンの状態を表示文にする", "処理": "型を検査し、idle・running・stopping を対応する表示文にする", "引数": {"state": "停止ボタンの状態（str）"}, "戻り値": "表示用の文字列", "エラー": {"TypeError": "state が str でない", "ValueError": "state が idle・running・stopping 以外"}}
def neo_chat_stop_button_label(state: str) -> str:
    # 文字列以外は表示の対応を決められないので型エラーにする
    if not isinstance(state, str):
        raise TypeError("停止ボタンの状態は str で指定してください")
    # 対応表にない値は仕様外なので ValueError にする
    if state not in _BUTTON_LABELS:
        raise ValueError("停止ボタンの状態は idle・running・stopping のどれかにしてください")
    return _BUTTON_LABELS[state]
