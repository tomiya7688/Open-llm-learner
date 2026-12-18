# 判断: 純粋関数。副作用なし。

_KNOWN_METRICS = ("loss", "accuracy", "perplexity", "rouge")


# {"責務":"評価の指標名が対応範囲内かを判定する","処理":"loss accuracy perplexity rouge のいずれかなら ok とし、それ以外は problems に理由を入れる","引数":"metric 評価の指標の str","戻り値":"dict ok は bool、problems は str のリスト","エラー":"型が str でなければ TypeError。範囲外は problems に入れる"}
def neo_eval_metric_check_u9379(metric):
    # 型は str だけを受け付ける。
    if type(metric) is not str:
        raise TypeError("metric は str が必要です")
    problems = []
    if metric not in _KNOWN_METRICS:
        problems.append(f"未対応の指標です: {metric}")
    return {"ok": not problems, "problems": problems}
