# 判断: 純粋関数。副作用なし。
# {"責務":"評価の指標の英語名を日本語のラベルにする","処理":"ppl・acc・bleu・rouge を「困惑度」「正解率」「BLEU」「ROUGE」に対応させ、他は拒否する","引数":"metric: 指標名（str、ppl・acc・bleu・rouge のいずれか）","戻り値":"日本語のラベル（str）","エラー":"str でない時は TypeError。4 種以外は ValueError"}
def neo_eval_metric_label_u9047(metric):
    # 型を先に確かめる
    if not isinstance(metric, str):
        raise TypeError("metric は str で指定してください")
    # 対応表にない指標は拒否する
    labels = {"ppl": "困惑度", "acc": "正解率", "bleu": "BLEU", "rouge": "ROUGE"}
    if metric not in labels:
        raise ValueError("metric は ppl・acc・bleu・rouge のいずれかである必要があります")
    return labels[metric]
