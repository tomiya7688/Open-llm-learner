# 判断: 純粋関数。副作用なし。

# 編集の状態と表示名の対応
_EDIT_STATE_LABELS = {"none": "編集なし", "editing": "編集中", "saved": "保存済み"}


# {"責務": "編集の状態を表示名にする", "処理": "型を検査し、none・editing・saved を対応する表示名にする", "引数": {"state": "編集の状態（str）"}, "戻り値": "表示名の文字列", "エラー": {"TypeError": "state が str でない", "ValueError": "state が none・editing・saved 以外"}}
def neo_chat_edit_state_label(state: str) -> str:
    # 文字列以外は表示名を決められないので型エラーにする
    if not isinstance(state, str):
        raise TypeError("編集の状態は str で指定してください")
    # 対応表にない値は仕様外なので ValueError にする
    if state not in _EDIT_STATE_LABELS:
        raise ValueError("編集の状態は none・editing・saved のどれかにしてください")
    return _EDIT_STATE_LABELS[state]
