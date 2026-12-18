# 判断: 純粋関数。副作用なし。
# 前回との差を「+N.N」「-N.N」「±0.0」の文にする（U9043）。外部への通信・保存は行わない。

import math

# {"責務":"前回との差（float）を符号付き小数 1 桁の文にする","処理":"型と有限性を確かめ、小数 1 桁に丸めた結果が 0.0 なら「±0.0」、正なら「+」、負なら「-」を付ける","引数":"delta: float（今回 − 前回）","戻り値":"str（例: +1.5, -0.3, ±0.0）","エラー":"型が違う時は TypeError、無限大や非数は ValueError"}
def neo_eval_delta_text(delta):
    # float 以外（int・bool を含む）は拒否する
    if not isinstance(delta, float):
        raise TypeError("delta は float で指定してください")
    # 無限大や非数は差として扱えないので拒否する
    if not math.isfinite(delta):
        raise ValueError("delta は有限の値で指定してください")
    # 表示の桁で 0.0 になる差は符号を付けない
    magnitude = f"{abs(delta):.1f}"
    if magnitude == "0.0":
        return "±0.0"
    if delta > 0:
        return f"+{magnitude}"
    return f"-{magnitude}"
