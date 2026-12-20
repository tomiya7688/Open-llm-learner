# 推論時学習（推論中に内部を更新する）の設定の上限を検査する純粋な関数（Issue #141）。steps は 0 以上 max_steps 以下の整数、lr は 0 より大きく max_lr 以下の数であることを確かめる。ファイルや状態には触れない。
# {"責務":{"check_limits":"推論時学習の更新回数 steps と学習率 lr が上限の範囲内かを検査する"},
#  "処理":["steps が bool でない int か確かめる","steps が 0 以上 max_steps 以下か確かめる","lr が bool でない数か確かめる","lr が 0 より大きく max_lr 以下か確かめる（NaN は不正）"],
#  "引数":{"steps":"推論時学習の更新回数（整数）","lr":"学習率（数）","max_steps":"更新回数の上限（既定 64）","max_lr":"学習率の上限（既定 1e-2）"},
#  "戻り値":"検査を通った (steps, lr) の組",
#  "エラー":"steps か lr の範囲外は ValueError、steps が整数でない・lr が数でない場合は TypeError",
#  "副作用":{"ファイル":"なし"}}

def check_limits(steps, lr, max_steps=64, max_lr=1e-2):
    # bool は int の下位型なので、整数としては扱わない
    if isinstance(steps, bool) or not isinstance(steps, int):
        raise TypeError("steps は整数にしてください")
    if steps < 0 or steps > max_steps:
        raise ValueError(f"steps は 0 以上 {max_steps} 以下にしてください: {steps}")
    if isinstance(lr, bool) or not isinstance(lr, (int, float)):
        raise TypeError("lr は数にしてください")
    # NaN は比較が偽になるため、この条件で不正として弾かれる
    if not (0 < lr <= max_lr):
        raise ValueError(f"lr は 0 より大きく {max_lr} 以下にしてください: {lr}")
    return (steps, lr)
