# 判断: 純粋関数。副作用なし。
"""通知の設定を表示名に変える純粋関数。"""


# {"責務":"通知の設定（英語の識別子）を日本語の表示名にする","処理":["setting の型を確かめる","対応表（all→すべて、mentions→メンションのみ、none→通知しない）で表示名を引く"],"引数":"setting（str。all・mentions・none のいずれか）","戻り値":"表示名（str）","エラー":"str 以外は TypeError、対応表に無い文字列は ValueError"}
def neo_chat_notify_label(setting):
    # 設定と表示名の対応表
    labels = {"all": "すべて", "mentions": "メンションのみ", "none": "通知しない"}
    # 型違いは値として扱わず拒否する
    if not isinstance(setting, str):
        raise TypeError("setting は str で指定してください")
    # 対応表に無い設定は弾く
    if setting not in labels:
        raise ValueError("setting は all・mentions・none のいずれかである必要があります")
    return labels[setting]
