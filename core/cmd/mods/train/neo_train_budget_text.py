# 判断: 純粋関数。副作用なし。
# 学習の上限時間（時間）を「上限 N.N 時間」の一行にする（U9416）。
# 外部への通信・ファイルの読み書き・時刻の取得は行わない。

import math


# {"責務":"学習の上限時間を表示用の一行にする","処理":["値が数値（int または float、bool を除く）かを確かめる","有限で 0 より大きいかを確かめる","小数 1 桁の「上限 N.N 時間」を返す"],"引数":{"hours":"学習の上限時間（float、時間）。0 より大きい有限な数"},"戻り値":"表示用の一行文字列","エラー":{"TypeError":"hours が数値でない（bool を含む）","ValueError":"hours が 0 以下または有限でない"}}
def neo_train_budget_text(hours):
    # 型を先に確かめる（bool は数値として扱わない）
    if isinstance(hours, bool) or not isinstance(hours, (int, float)):
        raise TypeError("学習の上限時間は数値（時間）で指定してください")
    # 値の範囲を確かめる
    if isinstance(hours, float) and not math.isfinite(hours):
        raise ValueError("学習の上限時間は有限な値である必要があります")
    if hours <= 0:
        raise ValueError("学習の上限時間は 0 より大きい値である必要があります")
    # 小数 1 桁で表示する
    return f"上限 {hours:.1f} 時間"
