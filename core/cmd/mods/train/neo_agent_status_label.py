# 判断: 純粋関数。副作用なし。
# エージェントの状態の英語名を、画面に出す日本語の表示名に変換する（U9196）。対応表にない状態は拒否する。
# {"責務":"エージェントの状態を日本語の表示名にする","処理":"idle・running・waiting・done・failed を対応する表示名にし、それ以外は拒否する","引数":"status: 状態の文字列","戻り値":"表示名の文字列","エラー":"status が str でない時は TypeError、未知の状態は ValueError"}

# 状態の英語名から表示名への対応表
_LABELS = {
    "idle": "待機",
    "running": "実行中",
    "waiting": "確認待ち",
    "done": "完了",
    "failed": "失敗",
}


# {"責務":"エージェントの状態を日本語の表示名にする","処理":"対応表で表示名を引く。対応表にない状態は ValueError にする","引数":"status: idle・running・waiting・done・failed のいずれかの str","戻り値":"表示名の str（待機・実行中・確認待ち・完了・失敗）","エラー":"TypeError: str でない場合。ValueError: 未知の状態の場合"}
def neo_agent_status_label(status: str) -> str:
    # 型を先に確認する
    if not isinstance(status, str):
        raise TypeError("status は str で指定してください")
    # 対応表にない状態は拒否する
    if status not in _LABELS:
        raise ValueError("未知の状態です")
    return _LABELS[status]
