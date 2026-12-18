# 判断: 純粋関数。副作用なし。
# 評価の点数が合格の線以上かを検査する（U9042）。外部への通信・保存は行わない。

# {"責務":"評価の点数（0〜1）が合格の線（0〜1）以上かを検査する","処理":"両方の型と範囲を確かめ、点数が合格の線以上なら ok、未満なら理由を problems に入れる","引数":"score: float 0〜1, pass_line: float 0〜1","戻り値":"{\"ok\": bool, \"problems\": [str]}","エラー":"型が違う時は TypeError、範囲外や非数は ValueError"}
def neo_eval_pass_check_u9042(score, pass_line):
    # float 以外は拒否する（int・bool も含む）
    for name, value in (("score", score), ("pass_line", pass_line)):
        if not isinstance(value, float):
            raise TypeError(f"{name} は float で指定してください")
        if not (0.0 <= value <= 1.0):
            raise ValueError(f"{name} は 0〜1 の範囲で指定してください")
    # 合格の線と同じ点数は合格とする
    if score >= pass_line:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["合格の線に届かない"]}
