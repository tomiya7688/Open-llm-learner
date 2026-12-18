# 判断: 評価指標は英語の 4 種だけを受け付け、対応する日本語のラベルに変換する。大文字小文字の違いは受け付けず、それ以外は ValueError とする。


# {"責務": "評価指標の英語名を日本語のラベルにする", "処理": "perplexity・accuracy・bleu・rouge をそれぞれ「困惑度」「正解率」「BLEU」「ROUGE」に対応させて返し、他は拒否する", "引数": {"metric": "評価指標の名前。perplexity・accuracy・bleu・rouge のいずれかの str"}, "戻り値": "日本語のラベル文字列", "エラー": {"TypeError": "metric が str でない", "ValueError": "metric が 4 種のいずれでもない"}}
def neo_eval_metric_label(metric: str) -> str:
    # 型を先に確認する
    if not isinstance(metric, str):
        raise TypeError("metric は str で指定してください")
    # 対応表にない指標は拒否する
    labels = {
        "perplexity": "困惑度",
        "accuracy": "正解率",
        "bleu": "BLEU",
        "rouge": "ROUGE",
    }
    if metric not in labels:
        raise ValueError("metric は perplexity・accuracy・bleu・rouge のいずれかである必要があります")
    return labels[metric]
