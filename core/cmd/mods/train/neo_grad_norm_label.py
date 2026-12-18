# 判断: 純粋関数。副作用なし。非有限値（NaN・無限大）と負の値は段階を決められないため ValueError とする。
# {"責務": "勾配の大きさを「安定」「大きい」「発散の恐れ」の日本語ラベルにする", "処理": "grad_norm の型と値を確かめ、10 未満なら「安定」、10 以上 100 未満なら「大きい」、100 以上なら「発散の恐れ」を返す", "引数": {"grad_norm": "勾配の大きさ。0 以上の有限な float（int も可、bool は不可）"}, "戻り値": "段階を示す日本語のラベル（str）", "エラー": {"TypeError": "grad_norm が数値でない、または bool である", "ValueError": "grad_norm が負、または有限でない"}}
import math


def neo_grad_norm_label(grad_norm: float) -> str:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(grad_norm, bool) or not isinstance(grad_norm, (int, float)):
        raise TypeError("grad_norm は数値で指定してください")
    # 値の範囲を確認する（NaN と無限大は段階を決められない）
    if isinstance(grad_norm, float) and not math.isfinite(grad_norm):
        raise ValueError("grad_norm は有限な値である必要があります")
    if grad_norm < 0:
        raise ValueError("grad_norm は 0 以上である必要があります")
    # 段階ごとにラベルを返す
    if grad_norm < 10:
        return "安定"
    if grad_norm < 100:
        return "大きい"
    return "発散の恐れ"
