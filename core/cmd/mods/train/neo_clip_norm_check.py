# 判断: 純粋関数。副作用なし。
import math


# {"責務": "勾配のクリップ値が上限以下かを検査する", "処理": "clip_value が 100 以下なら ok、超えたら problems に「クリップ値が大きい」を入れる", "引数": {"clip_value": "勾配のクリップ値。0 より大きい有限な数（int も可、bool は不可）"}, "戻り値": "ok（bool）と problems（list[str]）を持つ dict", "エラー": {"TypeError": "clip_value が数値でない（bool を含む）", "ValueError": "clip_value が 0 以下、または有限でない"}}
def neo_clip_norm_check(clip_value: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(clip_value, bool) or not isinstance(clip_value, (int, float)):
        raise TypeError("clip_value は数値で指定してください")
    # 仕様の前提（0 より大きく有限）を確認する
    if not math.isfinite(clip_value):
        raise ValueError("clip_value は有限な値である必要があります")
    if clip_value <= 0:
        raise ValueError("clip_value は 0 より大きい必要があります")
    # 上限 100 を超えたら問題として返す
    problems = []
    if clip_value > 100:
        problems.append("クリップ値が大きい")
    return {"ok": len(problems) == 0, "problems": problems}
