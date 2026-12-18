# 判断: 純粋関数。副作用なし。

# 停止の状態と表示文の対応
_STOP_LABELS = {"running": "生成中", "stopped": "停止した", "done": "完了"}


# {"責務": "生成の停止状態を表示文にする", "処理": "型を検査し、running・stopped・done を対応する表示文にする", "引数": {"state": "停止の状態（str）"}, "戻り値": "表示用の文字列", "エラー": {"TypeError": "state が str でない", "ValueError": "state が running・stopped・done 以外"}}
def neo_chat_stop_label(state: str) -> str:
    # 文字列以外は表示の対応が決められないので型エラーにする
    if not isinstance(state, str):
        raise TypeError("停止の状態は str で指定してください")
    # 対応表にない値は仕様外なので ValueError にする
    if state not in _STOP_LABELS:
        raise ValueError("停止の状態は running・stopped・done のどれかにしてください")
    return _STOP_LABELS[state]
