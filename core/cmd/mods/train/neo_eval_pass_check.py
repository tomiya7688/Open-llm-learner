# 判断: 仕様の「以上なら ok」を {"ok": ..., "problems": [...]} の形で返す。合格時は problems を空にし、不合格時は理由を 1 件入れる。有限でない値は範囲外として ValueError にする。
import math


# {"責務": "評価スコアが閾値以上かを判定する", "処理": "score が threshold 以上なら ok を true にし、未満なら理由を problems に入れる", "引数": {"score": "評価スコア。有限な float または int（bool 不可）", "threshold": "合格の閾値。有限な float または int（bool 不可）"}, "戻り値": "{\"ok\": 真偽値, \"problems\": 理由の文字列のリスト}", "エラー": {"TypeError": "score または threshold が数値でない（bool を含む）", "ValueError": "score または threshold が有限でない"}}
def eval_pass_check(score: float, threshold: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(score, bool) or not isinstance(score, (int, float)):
        raise TypeError("score は数値で指定してください")
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)):
        raise TypeError("threshold は数値で指定してください")
    # 値の範囲を確認する
    if isinstance(score, float) and not math.isfinite(score):
        raise ValueError("score は有限な値である必要があります")
    if isinstance(threshold, float) and not math.isfinite(threshold):
        raise ValueError("threshold は有限な値である必要があります")
    # 閾値以上なら合格、未満なら理由を 1 件返す
    if score >= threshold:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": [f"スコア {score} が閾値 {threshold} 未満です"]}
