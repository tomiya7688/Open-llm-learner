# GPU の使用率と方針から、学習が GPU を譲るべきかを判定する純粋な関数。ファイル I/O・ネットワークは使わない。標準ライブラリのみ。
# 判断: gpu_usage は int か float（bool は不可）で、0 以上 1 以下を要求する（NaN は不可）
# 判断: policy は "keep"・"yield_when_busy"・"always" の3つだけを受け付ける（大文字や前後の空白は不可）
# 判断: "yield_when_busy" は gpu_usage が 0.8 以上の時に譲る（0.8 ちょうども譲る）
# 判断: "always" は gpu_usage に関係なく常に譲る、"keep" は常に譲らない
# 判断: reason は判定の理由を日本語の文で返す

from __future__ import annotations


# 判断: "yield_when_busy" で譲る使用率の境目
_BUSY_THRESHOLD = 0.8


# {"責務":{"should_yield":"GPU の使用率と方針から、GPU を譲るかと、その理由を返す"},
#  "処理":["gpu_usage が 0 以上 1 以下の数か確かめる","policy が既定の3つのいずれかか確かめる","policy ごとに譲るかを決める","判定の理由を日本語の文にする","結果を辞書にして返す"],
#  "引数":{"gpu_usage":"GPU の使用率（0 以上 1 以下）","policy":"方針。\"keep\"・\"yield_when_busy\"・\"always\" のいずれか"},
#  "戻り値":{"yield":"GPU を譲るなら True（bool）","reason":"判定の理由の日本語の文（str）"},
#  "副作用":"なし",
#  "エラー":{"TypeError":"gpu_usage が int か float でない時（bool を含む）、policy が str でない時","ValueError":"gpu_usage が 0 未満・1 超・NaN の時、policy が既定の3つ以外の時"},
#  "補足":["yield_when_busy は使用率が 0.8 未満なら譲らず、利用者の作業を邪魔しない程度に GPU を使う"]}
def should_yield(gpu_usage: float, policy: str) -> dict:
    # 使用率の型と範囲を確かめる（NaN は比較が偽になるので、範囲の確認で弾かれる）
    if isinstance(gpu_usage, bool) or not isinstance(gpu_usage, (int, float)):
        raise TypeError("gpu_usage は int か float で指定してください")
    if not (0 <= gpu_usage <= 1):
        raise ValueError("gpu_usage は 0 以上 1 以下で指定してください")

    # 方針の型と値を確かめる
    if not isinstance(policy, str):
        raise TypeError("policy は str で指定してください")
    if policy not in ("keep", "yield_when_busy", "always"):
        raise ValueError("policy は keep・yield_when_busy・always のいずれかにしてください")

    # 方針ごとに、譲るかと理由を決める
    if policy == "always":
        # 方針が常に譲る場合は、使用率を見ずに譲る
        return {"yield": True, "reason": "方針が always のため、常に GPU を譲ります"}
    if policy == "keep":
        # 方針が常に保つ場合は、使用率を見ずに譲らない
        return {"yield": False, "reason": "方針が keep のため、GPU を譲りません"}

    # ここまで来たら yield_when_busy。使用率が境目以上なら譲る
    if gpu_usage >= _BUSY_THRESHOLD:
        return {"yield": True, "reason": "GPU の使用率 " + str(gpu_usage) + " が " + str(_BUSY_THRESHOLD) + " 以上のため、GPU を譲ります"}
    return {"yield": False, "reason": "GPU の使用率 " + str(gpu_usage) + " が " + str(_BUSY_THRESHOLD) + " 未満のため、GPU を譲りません"}
