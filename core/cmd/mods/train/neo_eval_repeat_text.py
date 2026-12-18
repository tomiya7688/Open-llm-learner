# 判断: 純粋関数。副作用なし。
# 評価の繰り返し回数を「N 回繰り返す」の文にする。外部への通信・保存は行わない。

# 繰り返し回数の下限と上限
_MIN_REPEAT = 1
_MAX_REPEAT = 20


# {"責務":"評価の繰り返し回数を「N 回繰り返す」の文にする","処理":"回数の型と範囲を確かめ、範囲内なら文を組み立てる","引数":"repeat: int 1〜20（評価の繰り返し回数）","戻り値":"「N 回繰り返す」の文（str）","エラー":"型が違う時（bool を含む）は TypeError、範囲外は ValueError"}
def neo_eval_repeat_text(repeat):
    # bool は int の仲間だが回数として扱わず拒否する
    if isinstance(repeat, bool) or not isinstance(repeat, int):
        raise TypeError("repeat は int で指定してください")
    if not (_MIN_REPEAT <= repeat <= _MAX_REPEAT):
        raise ValueError("repeat は 1 以上 20 以下で指定してください")
    return f"{repeat} 回繰り返す"
