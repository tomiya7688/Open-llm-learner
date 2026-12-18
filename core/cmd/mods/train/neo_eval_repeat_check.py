# 判断: 純粋関数。副作用なし。
# 評価の繰り返し回数が 1 以上 20 以下かを検査する。外部への通信・保存は行わない。

# 繰り返し回数の下限と上限
_MIN_REPEAT = 1
_MAX_REPEAT = 20


# {"責務":"評価の繰り返し回数が 1 以上 20 以下かを検査する","処理":"回数の型を確かめ、範囲内なら ok、範囲外なら理由を problems に入れる","引数":"repeat: int（評価の繰り返し回数）","戻り値":"{ok: bool, problems: [str]} の辞書","エラー":"型が違う時（bool を含む）は TypeError"}
def neo_eval_repeat_check(repeat):
    # bool は int の仲間だが回数として扱わず拒否する
    if isinstance(repeat, bool) or not isinstance(repeat, int):
        raise TypeError("repeat は int で指定してください")
    # 範囲内なら問題なし、範囲外なら問題として返す
    if _MIN_REPEAT <= repeat <= _MAX_REPEAT:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["繰り返し回数が 1 以上 20 以下の範囲外"]}
