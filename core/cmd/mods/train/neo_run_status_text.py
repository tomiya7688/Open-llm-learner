# 判断: 実行状態は既知の 5 種だけを受け付ける。大文字小文字や前後の空白は区別し、未知の値は ValueError、型違いは TypeError とする。
_RUN_STATUS_LABELS = {
    "queued": "待機中",
    "running": "実行中",
    "paused": "一時停止",
    "done": "完了",
    "failed": "失敗",
}


# {"責務": "実行状態の英語名を日本語の表示名にする", "処理": "既知の 5 種の状態を対応表で引き、対応する日本語の文字列を返す", "引数": {"status": "実行状態の文字列。queued running paused done failed のいずれか"}, "戻り値": "日本語の表示名（待機中・実行中・一時停止・完了・失敗のいずれか）", "エラー": {"TypeError": "status が str でない（bool を含む）", "ValueError": "status が既知の 5 種のいずれでもない"}}
def neo_run_status_text(status: str) -> str:
    # 型を先に確認する（bool や None も str ではないため拒否する）
    if not isinstance(status, str):
        raise TypeError("status は str で指定してください")
    # 対応表にない値（大文字や空白を含む値を含む）は受け付けない
    if status not in _RUN_STATUS_LABELS:
        raise ValueError("未知の実行状態です")
    return _RUN_STATUS_LABELS[status]
