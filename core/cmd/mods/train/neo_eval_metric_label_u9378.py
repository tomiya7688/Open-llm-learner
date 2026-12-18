# 判断: 純粋関数。副作用なし。

_METRIC_LABELS = {
    "loss": "損失",
    "accuracy": "正解率",
    "perplexity": "パープレキシティ",
    "rouge": "ROUGE",
}


# {"責務":"評価の指標名を表示名に変える","処理":"loss accuracy perplexity rouge を対応する表示名に変換する","引数":"metric 評価の指標の str","戻り値":"str 表示名","エラー":"型が str でなければ TypeError。上記以外の指標は ValueError"}
def neo_eval_metric_label_u9378(metric):
    # 型は str だけを受け付ける。
    if type(metric) is not str:
        raise TypeError("metric は str が必要です")
    # 対応表にない指標は拒否する。
    if metric not in _METRIC_LABELS:
        raise ValueError(f"未対応の指標です: {metric}")
    return _METRIC_LABELS[metric]
