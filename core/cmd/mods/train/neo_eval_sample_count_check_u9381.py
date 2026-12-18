# 判断: 純粋関数。副作用なし。
# 評価の件数が 1 以上 1000000 以下かを検査する（U9381）。外部への通信・保存は行わない。

# 評価件数の下限と上限
_MIN_COUNT = 1
_MAX_COUNT = 1000000


# {"責務":"評価の件数が 1 以上 1000000 以下かを検査する","処理":"件数の型を確かめ、範囲内なら ok、範囲外なら理由を problems に入れる","引数":"count: int（評価の件数）","戻り値":"{ok: bool, problems: [str]} の辞書","エラー":"型が違う時（bool を含む）は TypeError"}
def neo_eval_sample_count_check_u9381(count):
    # bool は int の仲間だが件数として扱わず拒否する
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    # 範囲内なら問題なし、範囲外なら問題として返す
    if _MIN_COUNT <= count <= _MAX_COUNT:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["評価件数が 1 以上 1000000 以下の範囲外"]}
