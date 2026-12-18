# 判断: 純粋関数。副作用なし。
import math


# {"責務":"重み減衰の大きさが上限以内かを検査する","処理":"weight_decay が 1.0 以下なら ok にする。超えたら problems に「重み減衰が大きすぎる」を 1 件入れる","引数":{"weight_decay":"重み減衰。0 以上の float（int も可、bool は不可）。有限な値"},"戻り値":"ok（bool）と problems（list[str]）を持つ辞書","エラー":{"TypeError":"weight_decay が数値でない（bool を含む）","ValueError":"weight_decay が負、または有限な値でない"}}
def neo_weight_decay_check_u8923(weight_decay: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(weight_decay, bool) or not isinstance(weight_decay, (int, float)):
        raise TypeError("weight_decay は数値で指定してください")
    # 値の範囲を確認する（有限で 0 以上）
    if isinstance(weight_decay, float) and not math.isfinite(weight_decay):
        raise ValueError("weight_decay は有限な値である必要があります")
    if weight_decay < 0:
        raise ValueError("weight_decay は 0 以上である必要があります")
    # 1.0 以下なら ok、超えたら問題を入れる
    if weight_decay <= 1.0:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["重み減衰が大きすぎる"]}
