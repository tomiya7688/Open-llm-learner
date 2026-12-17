# 判断: 一時停止の理由は既知の 3 種だけを受け付ける。未知の値は ValueError、型違い（bool を含む）は TypeError とする。
_PAUSE_REASON_LABELS = {
    "user": "手動で停止",
    "schedule": "時間帯の外",
    "resource": "資源の不足",
}


# {"責務": "一時停止の理由の英語名を日本語の表示名にする", "処理": "既知の 3 種の理由を対応表で引き、対応する日本語の文字列を返す", "引数": {"reason": "一時停止の理由。user schedule resource のいずれか"}, "戻り値": "日本語の表示名（手動で停止・時間帯の外・資源の不足のいずれか）", "エラー": {"TypeError": "reason が str でない（bool を含む）", "ValueError": "reason が既知の 3 種のいずれでもない"}}
def neo_pause_reason_text(reason: str) -> str:
    # 型を先に確認する（bool や None も str ではないため拒否する）
    if not isinstance(reason, str):
        raise TypeError("reason は str で指定してください")
    # 対応表にない値は受け付けない
    if reason not in _PAUSE_REASON_LABELS:
        raise ValueError("未知の一時停止の理由です")
    return _PAUSE_REASON_LABELS[reason]
