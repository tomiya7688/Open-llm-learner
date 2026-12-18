# 判断: 純粋関数。副作用なし。

_DELTA_MIN = -50.0
_DELTA_MAX = 50.0


# {"責務":"前回との差が許容範囲内かを判定する","処理":"差が -50.0 以上 50.0 以下なら ok とし、範囲外なら problems に理由を入れる","引数":"delta 前回との差の float","戻り値":"dict ok は bool、problems は str のリスト","エラー":"型が float でなければ TypeError。範囲外は ValueError ではなく problems に入れる"}
def neo_eval_delta_check_u9377(delta):
    # 型は float だけを受け付ける。bool と int は型違いとして拒否する。
    if type(delta) is not float:
        raise TypeError("delta は float が必要です")
    problems = []
    # NaN は比較が偽になるため、範囲外として problems に入る。
    if not (_DELTA_MIN <= delta <= _DELTA_MAX):
        problems.append(
            f"前回との差 {delta} が {_DELTA_MIN} 以上 {_DELTA_MAX} 以下の範囲外です"
        )
    return {"ok": not problems, "problems": problems}
