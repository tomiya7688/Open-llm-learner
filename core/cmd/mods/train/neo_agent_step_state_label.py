# 判断: 純粋関数。副作用なし。

# 手順の状態の識別子と表示名の対応
STATE_LABELS = {"waiting": "待機中", "running": "実行中", "done": "完了", "failed": "失敗"}


# {"責務":"手順の状態の識別子を表示名に変える","処理":"str 型を確認し、waiting・running・done・failed のいずれかなら対応する表示名を返し、それ以外は拒否する","引数":{"state":"手順の状態（str: waiting・running・done・failed）"},"戻り値":"表示名（str）","エラー":{"TypeError":"引数が str でない（bool を含む）","ValueError":"状態が waiting・running・done・failed のいずれでもない"}}
def neo_agent_step_state_label(state: str) -> str:
    # 型を先に確認する
    if not isinstance(state, str):
        raise TypeError("state は str で指定してください")
    # 定義にない状態は表示名を作らない（大文字小文字も区別する）
    if state not in STATE_LABELS:
        raise ValueError("state は waiting・running・done・failed のいずれかで指定してください")
    return STATE_LABELS[state]
