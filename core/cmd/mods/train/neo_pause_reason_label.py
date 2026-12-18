# 判断: 純粋関数。副作用なし。
# {"責務": "停止の理由を日本語の表示名にする", "処理": "user・thermal・memory・schedule を「利用者の操作」「温度が高い」「メモリ不足」「時間帯の外」に変換する", "引数": {"reason": "停止の理由の文字列。user・thermal・memory・schedule のいずれか"}, "戻り値": "日本語の表示名の文字列", "エラー": {"TypeError": "reason が str でない", "ValueError": "reason が user・thermal・memory・schedule のいずれでもない"}}
def neo_pause_reason_label(reason: str) -> str:
    # 型を先に確認する（bool は str ではないため TypeError になる）
    if not isinstance(reason, str):
        raise TypeError("reason は str で指定してください")
    # 表示名の対応表（仕様の 4 種類のみ）
    labels = {
        "user": "利用者の操作",
        "thermal": "温度が高い",
        "memory": "メモリ不足",
        "schedule": "時間帯の外",
    }
    if reason not in labels:
        raise ValueError("reason は user・thermal・memory・schedule のいずれかである必要があります")
    return labels[reason]
