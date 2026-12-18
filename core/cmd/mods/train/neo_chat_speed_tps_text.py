# 判断: 純粋関数。副作用なし。
# 生成の速さ（トークン毎秒）を表示文に変える（U9280）。外部への通信・保存は行わない。

import math


# {"責務":"生成の速さを「N.N トークン/秒」の表示文にする","処理":"float か確かめ、0 より大きく有限の値なら小数第 1 位の表示文を作る","引数":{"tps":"生成の速さ（float、トークン毎秒）"},"戻り値":"表示文（str）","エラー":"float でない・bool・int の時は TypeError。0 以下・無限大・NaN の時は ValueError"}
def neo_chat_speed_tps_text(tps):
    # int や bool は float として扱わず拒否する
    if isinstance(tps, bool) or not isinstance(tps, float):
        raise TypeError("生成の速さは float で指定してください")
    if not math.isfinite(tps) or tps <= 0:
        raise ValueError("生成の速さは 0 より大きい有限の値で指定してください")
    return f"{tps:.1f} トークン/秒"
