# 学習途中の検証（U3720）。同じ入力に対する出力の安定性（空の出力・長さのばらつき）を、純粋関数で数える。
# {"責務":{"module":"同じ prompt で複数回に得た出力の文字列一覧から、空の出力の数と長さの最小・最大を数え、安定かどうかを判定する"},
#  "処理":["stability_report: 出力一覧を検査し、空の数・最大長・最小長・判定を返す"],
#  "引数":[],"戻り値":[],"副作用":{"なし":"外部への書き込み・通信はしない"},
#  "補足":"長さは文字数（len）で数える。判定は学習画面に一覧で出す値の元になる"}


# {"責務":{"stability_report":"同じ prompt の出力一覧から、空の出力の数・長さの最大と最小・安定かどうかの判定を返す"},
#  "処理":["出力が一覧で、空でないことを確かめる","各出力が文字列であることを確かめる","空の出力（長さ 0）の数を数える","文字数の最大と最小を求める","空が無く、最小が 0 より大きく、最大が比率の上限以下なら ok を真にする"],
#  "引数":{"outputs":"同じ prompt で複数回に得た出力の文字列一覧","max_len_ratio":"最大長が最小長の何倍まで許すかの比率（正の実数・既定 3.0）"},
#  "戻り値":{"result":"empty（空の数）・max_len・min_len（文字数）・ok（安定なら真）を持つ dict"},
#  "副作用":{"なし":"outputs を書き換えない"},
#  "エラー":{"ValueError":"出力が一覧でない・空・文字列でない要素がある時、比率が正の実数でない時"},
#  "補足":"最小長が 0 の時は空の出力があるので ok は偽になる。比率の判定は最小長が 0 より大きい時だけ行う"}
def stability_report(outputs, max_len_ratio=3.0):
    if not isinstance(outputs, (list, tuple)):
        raise ValueError("outputs は一覧（list）で渡してください")
    if len(outputs) == 0:
        raise ValueError("outputs は 1 件以上必要です")
    if isinstance(max_len_ratio, bool) or not isinstance(max_len_ratio, (int, float)):
        raise ValueError("max_len_ratio は実数で指定してください")
    if not (max_len_ratio > 0):
        raise ValueError("max_len_ratio は正の数にしてください")

    # 各出力が文字列であることを確かめ、長さを集める。
    lengths = []
    for text in outputs:
        if not isinstance(text, str):
            raise ValueError("出力は文字列で渡してください")
        lengths.append(len(text))

    # 空の出力（長さ 0）の数と、長さの最大・最小を求める。
    empty = sum(1 for n in lengths if n == 0)
    max_len = max(lengths)
    min_len = min(lengths)

    # 空が無く、最小長が正で、最大長が比率の上限以下なら安定とみなす。
    ok = empty == 0
    if min_len > 0 and max_len > max_len_ratio * min_len:
        ok = False
    return {"empty": empty, "max_len": max_len, "min_len": min_len, "ok": ok}
