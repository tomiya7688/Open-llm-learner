"""バッチサイズの変更に合わせて学習率を線形比例で調整する純粋関数の定義。

設計書: docs/design/user-utilities-18.md の R18 節。
外部状態を持たず、入力を変更しない。
"""

import math


# {"責務": "基準バッチから新しいバッチに変えたとき、学習率を線形比例で合わせる", "処理": "base_lr * new_batch / base_batch を計算し float で返す。事前に各引数の型と値を検査する", "引数": "base_lr: float（0 より大きく有限）、base_batch: int（1 以上）、new_batch: int（1 以上）", "戻り値": "float（base_lr * new_batch / base_batch）", "エラー": "型が違えば TypeError。0 以下、NaN、無限大の値は ValueError", "補足": "bool は int の一種だが数値として扱わないため TypeError にする。入力は変更しない"}
def scale_lr_by_batch(base_lr, base_batch, new_batch):
    # 学習率は整数も受け付けるが、bool は数値として扱わない
    if isinstance(base_lr, bool) or not isinstance(base_lr, (int, float)):
        raise TypeError("base_lr は int か float で指定してください")
    # バッチは整数のみ受け付ける（bool は除外）
    if isinstance(base_batch, bool) or not isinstance(base_batch, int):
        raise TypeError("base_batch は int で指定してください")
    if isinstance(new_batch, bool) or not isinstance(new_batch, int):
        raise TypeError("new_batch は int で指定してください")

    # NaN と無限大は学習率として使えないので先に弾く
    if not math.isfinite(base_lr):
        raise ValueError("base_lr は有限の値で指定してください")
    if base_lr <= 0:
        raise ValueError("base_lr は 0 より大きい値で指定してください")
    if base_batch < 1:
        raise ValueError("base_batch は 1 以上で指定してください")
    if new_batch < 1:
        raise ValueError("new_batch は 1 以上で指定してください")

    # 線形比例: バッチが n 倍になれば学習率も n 倍にする
    return float(base_lr) * new_batch / base_batch
