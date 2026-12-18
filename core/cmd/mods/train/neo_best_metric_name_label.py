# 判断: 純粋関数。副作用なし。対象は loss・ppl・acc の 3 種類だけとし、大文字小文字と前後の空白は区別する。
# {"責務": "最良の基準名を日本語のラベルにする", "処理": "metric が str か確認し、loss・ppl・acc をそれぞれ「損失」「困惑度」「正解率」に変換して返す", "引数": {"metric": "最良の基準名。loss・ppl・acc のいずれか（str）"}, "戻り値": "日本語のラベル（str）", "エラー": {"TypeError": "metric が str でない", "ValueError": "metric が loss・ppl・acc 以外の文字列"}}
def neo_best_metric_name_label(metric: str) -> str:
    # 型を先に確認する（str 以外は対象にしない）
    if not isinstance(metric, str):
        raise TypeError("metric は str で指定してください")
    # 基準名を日本語のラベルに変換する
    labels = {"loss": "損失", "ppl": "困惑度", "acc": "正解率"}
    if metric not in labels:
        raise ValueError("metric は loss・ppl・acc のいずれかである必要があります")
    return labels[metric]
