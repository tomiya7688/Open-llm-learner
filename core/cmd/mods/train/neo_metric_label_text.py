# 判断: 指標は小文字の loss・ppl・acc だけを受け付け、大文字や空白付きは別の値として ValueError にする（仕様どおり）。
# 指標名から表示名への対応表
_LABELS = {
    "loss": "損失",
    "ppl": "困惑度",
    "acc": "正答率",
}


# {"責務": "評価指標の内部名を日本語の表示名にする", "処理": "loss・ppl・acc のいずれかを「損失」「困惑度」「正答率」に対応づける", "引数": {"metric": "指標名。文字列 loss・ppl・acc のいずれか"}, "戻り値": "日本語の表示名の文字列", "エラー": {"TypeError": "metric が文字列でない", "ValueError": "metric が loss・ppl・acc のどれでもない"}}
def metric_label_text(metric: str) -> str:
    # 型を先に確認する
    if not isinstance(metric, str):
        raise TypeError("metric は str で指定してください")
    # 対応表にない指標名は範囲外として扱う
    if metric not in _LABELS:
        raise ValueError("metric は loss・ppl・acc のいずれかである必要があります")
    return _LABELS[metric]
