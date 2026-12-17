# 判断: 学習率は有限で 0 より大きい int または float を受け付ける。bool は数値として扱わない。表示は format(lr, '.4g') の有効数字 4 桁とし、小さい値は指数表記になる（例: 1e-05）。
"""学習率を表示用の一行にするモジュール。外部接続・ファイル書き込み・GUI は行わない。"""

import math


# {"責務": "学習率を有効数字 4 桁の表示用の一行にする", "処理": "型と値を検査し、「学習率 」に format(lr, '.4g') の結果を続けた文字列を作る", "引数": "lr: 学習率（有限で 0 より大きい int または float）", "戻り値": "「学習率 0.0003」の形式の str", "エラー": "lr が bool または数値以外の場合は TypeError。非有限（nan・inf）または 0 以下の場合は ValueError"}
def lr_line(lr: float) -> str:
    # bool は数値として扱わず拒否する
    if isinstance(lr, bool) or not isinstance(lr, (int, float)):
        raise TypeError("lr は数値で指定してください")

    # nan や inf は学習率として使えないので拒否する
    if not math.isfinite(lr):
        raise ValueError(f"lr は有限の値にしてください: {lr}")

    # 0 以下の学習率は更新できないので拒否する
    if lr <= 0:
        raise ValueError(f"lr は 0 より大きくしてください: {lr}")

    # 有効数字 4 桁で表示する
    return f"学習率 {format(lr, '.4g')}"
