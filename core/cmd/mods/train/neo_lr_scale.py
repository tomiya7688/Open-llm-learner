# Neo の基準学習率を、基準バッチ件数から現在のバッチ件数へ線形に合わせる純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: base_lr は int も受け入れ、float にして計算する（bool は数値とみなさない）
# 判断: 割り切れなくても線形の値をそのまま返し、丸めない
# 判断: 結果が無限大になる時は ValueError にする

import math


# {"責務":{"scale_lr":"基準の学習率を、バッチ件数の比に比例させた学習率にする（線形スケーリング）"},
#  "処理":["base_lr が bool または int/float 以外なら TypeError にする","base_lr を float にし、有限で 0 より大きいか確かめる","base_batch と batch が bool または int 以外なら TypeError にする","base_batch と batch が 1 未満なら ValueError にする","base_lr × batch ÷ base_batch を計算する","結果が有限でなければ ValueError にする"],
#  "引数":{"base_lr":"基準の学習率。0 より大きい有限な数","base_batch":"基準のバッチ件数。1 以上の整数","batch":"現在のバッチ件数。1 以上の整数"},
#  "戻り値":"線形に合わせた学習率（float）",
#  "副作用":"なし",
#  "エラー":{"TypeError":"引数の型が違う時（bool を含む）","ValueError":"base_lr が 0 以下・非有限、件数が 1 未満、または結果が非有限の時"},
#  "補足":["batch が base_batch と同じなら base_lr をそのまま返す"]}
def scale_lr(base_lr: float, base_batch: int, batch: int) -> float:
    # 型を確かめる。bool は数値とみなさない
    if isinstance(base_lr, bool) or not isinstance(base_lr, (int, float)):
        raise TypeError("base_lr は数値で指定してください")
    if isinstance(base_batch, bool) or not isinstance(base_batch, int):
        raise TypeError("base_batch は整数で指定してください")
    if isinstance(batch, bool) or not isinstance(batch, int):
        raise TypeError("batch は整数で指定してください")

    # 学習率は float にそろえる。大きすぎる整数は変換できないので弾く
    try:
        lr = float(base_lr)
    except OverflowError:
        raise ValueError("base_lr が大きすぎます")
    if not math.isfinite(lr) or lr <= 0:
        raise ValueError("base_lr は 0 より大きい有限な数で指定してください")

    # 件数の値を確かめる
    if base_batch < 1:
        raise ValueError("base_batch は 1 以上で指定してください")
    if batch < 1:
        raise ValueError("batch は 1 以上で指定してください")

    # 線形に合わせる。計算で溢れた時は非有限として弾く
    try:
        scaled = lr * batch / base_batch
    except OverflowError:
        raise ValueError("計算結果が大きすぎます")
    if not math.isfinite(scaled):
        raise ValueError("計算結果が有限な数になりません")
    return scaled
