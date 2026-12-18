# 判断: 純粋関数。副作用なし。
"""重みの減衰（float）を「減衰 N.NNN」の表示文字列にする純粋関数。"""

import math


# {"責務":"重みの減衰を「減衰 N.NNN」の表示文字列にする","処理":["値が数（bool を除く）かを確かめる","負や非有限値は拒否する","小数第3位まで書式化して前に「減衰 」を付ける"],"引数":{"decay":"重みの減衰（float、0 以上）"},"戻り値":"「減衰 N.NNN」形式の str","エラー":"数でない時（bool を含む）は TypeError、負・NaN・無限大は ValueError"}
def neo_train_weight_decay_text(decay):
    # bool は int の一種だが、減衰の値としては扱わず拒否する
    if isinstance(decay, bool) or not isinstance(decay, (int, float)):
        raise TypeError("重みの減衰は float で指定してください")
    # NaN と無限大は表示できないので拒否する
    if not math.isfinite(decay):
        raise ValueError("重みの減衰は有限の値にしてください")
    if decay < 0:
        raise ValueError("重みの減衰は 0 以上にしてください")
    return f"減衰 {float(decay):.3f}"
