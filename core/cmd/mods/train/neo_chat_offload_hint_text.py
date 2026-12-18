# 判断: 純粋関数。副作用なし。

import math


# {"責務": "空き VRAM と必要 VRAM から、CPU への退避が要るかの案内文を作る", "処理": "両方の値を確かめ、空きが必要以上なら「VRAM 内で動く」、足りなければ「一部を CPU へ退避」にする", "引数": {"free_gb": "空き VRAM（float 以上、GB）", "need_gb": "必要 VRAM（float 以上、GB）"}, "戻り値": "案内文（str）", "エラー": {"TypeError": "数値（int・float）以外、bool を含む", "ValueError": "負の値、NaN"}}
def neo_chat_offload_hint_text(free_gb: float, need_gb: float) -> str:
    # 整数の GB 指定も数値として受け、bool は値として扱わない
    for name, value in (("free_gb", free_gb), ("need_gb", need_gb)):
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise TypeError(f"{name} は数値で指定してください")
    # NaN と負の値は、容量として意味を持たないので値エラーにする
    for name, value in (("free_gb", free_gb), ("need_gb", need_gb)):
        if math.isnan(value) or value < 0:
            raise ValueError(f"{name} は 0 以上の数にしてください")
    if free_gb >= need_gb:
        return "VRAM 内で動く"
    return "一部を CPU へ退避"
