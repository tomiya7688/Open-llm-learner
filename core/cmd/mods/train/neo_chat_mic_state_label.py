# 判断: 純粋関数。副作用なし。
"""マイクの状態を表示名に変える純粋関数。"""


# {"責務":"マイクの状態（英語の識別子）を日本語の表示名にする","処理":["state の型を確かめる","対応表（off→オフ、listening→聞き取り中、muted→ミュート）で表示名を引く"],"引数":"state（str。off・listening・muted のいずれか）","戻り値":"表示名（str）","エラー":"str 以外は TypeError、対応表に無い文字列は ValueError"}
def neo_chat_mic_state_label(state):
    # 状態と表示名の対応表
    labels = {"off": "オフ", "listening": "聞き取り中", "muted": "ミュート"}
    # 型違いは値として扱わず拒否する
    if not isinstance(state, str):
        raise TypeError("state は str で指定してください")
    # 対応表に無い状態は弾く
    if state not in labels:
        raise ValueError("state は off・listening・muted のいずれかである必要があります")
    return labels[state]
