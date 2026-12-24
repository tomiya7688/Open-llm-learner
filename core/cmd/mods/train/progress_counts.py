# 評価の進み具合（完了件数・全体件数・割合）を作る純粋な補助関数。入出力だけを持ち、副作用は無い。
# {"責務":{"module":"完了件数と全体件数から進捗の辞書を作り、不正な入力を拒否する"},
#  "処理":["done と total が整数で、0 以上で、done が total 以下かを確かめる","fraction を done / total（total が 0 なら 0.0）で出す"]}


# {"責務":"完了件数と全体件数から進捗の辞書を作る",
#  "処理":["done と total を検査する","割合を 0 以上 1 以下の小数で求める","done・total・fraction の辞書を返す"],
#  "引数":{"done":"完了した件数（0 以上の整数）","total":"全体の件数（0 以上の整数で done 以上）"},
#  "戻り値":{"done":"完了件数","total":"全体件数","fraction":"完了の割合（0.0 から 1.0）"},
#  "エラー":"整数でない、負の数、done が total を超える場合は ValueError",
#  "副作用":"無し"}
def progress_snapshot(done, total):
    # bool は int の一種だが、件数としては受け付けない
    for name, value in (("done", done), ("total", total)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"{name} は整数で指定してください")
        if value < 0:
            raise ValueError(f"{name} は 0 以上で指定してください")
    if done > total:
        raise ValueError("done は total 以下で指定してください")
    # 全体が 0 件のときは割合を 0.0 とする（0 で割らない）
    fraction = done / total if total else 0.0
    return {"done": done, "total": total, "fraction": float(fraction)}
