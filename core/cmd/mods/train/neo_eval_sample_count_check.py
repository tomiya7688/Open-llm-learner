# 判断: 純粋関数。副作用なし。
# 評価の件数が十分か（30 件以上か）を検査する（U9045）。外部への通信・保存は行わない。

# 評価件数の下限
_MIN_SAMPLE_COUNT = 30


# {"責務":"評価の件数が 30 件以上かを検査する","処理":"件数の型と範囲を確かめ、30 以上なら ok、未満なら理由を problems に入れる","引数":"count: int 0 以上（評価の件数）","戻り値":"{\"ok\": bool, \"problems\": [str]}","エラー":"型が違う時（bool を含む）は TypeError、0 未満は ValueError"}
def neo_eval_sample_count_check(count):
    # bool は int の仲間だが件数として扱わず拒否する
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if count < 0:
        raise ValueError("count は 0 以上で指定してください")
    if count >= _MIN_SAMPLE_COUNT:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["評価件数が少ない"]}
