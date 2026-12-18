# 判断: 範囲外（batches が 1 未満、容量や空きが負または有限でない）は ValueError、型違い（bool を含む）は TypeError とする。容量の比較結果だけを {"ok": ..., "problems": [...]} で返す。
import math


# {"責務": "バッチ分の必要容量が空き容量に収まるかを判定する", "処理": "batches と per_batch_mb の積を求め、free_mb 以下なら ok、超えるなら不足の理由を problems に入れて返す", "引数": {"batches": "バッチ数。1 以上の int", "per_batch_mb": "1 件あたりの容量（MB）。0 以上の有限な数", "free_mb": "空き容量（MB）。0 以上の有限な数"}, "戻り値": "{\"ok\": 収まれば True, \"problems\": 問題の一覧}", "エラー": {"TypeError": "引数が数値または int でない（bool を含む）", "ValueError": "batches が 1 未満、または容量や空きが負または有限でない"}}
def neo_batch_mem_check(batches: int, per_batch_mb: float, free_mb: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(batches, bool) or not isinstance(batches, int):
        raise TypeError("batches は int で指定してください")
    for name, value in (("per_batch_mb", per_batch_mb), ("free_mb", free_mb)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} は数値で指定してください")
    # 値の範囲を確認する
    if batches < 1:
        raise ValueError("batches は 1 以上である必要があります")
    for name, value in (("per_batch_mb", per_batch_mb), ("free_mb", free_mb)):
        if isinstance(value, float) and not math.isfinite(value):
            raise ValueError(f"{name} は有限な値である必要があります")
        if value < 0:
            raise ValueError(f"{name} は 0 以上である必要があります")
    # 必要容量を求めて空き容量と比べる
    need_mb = batches * per_batch_mb
    if need_mb <= free_mb:
        return {"ok": True, "problems": []}
    # 超えた時は、不足の理由を一件だけ入れて返す
    return {"ok": False, "problems": [f"必要な容量 {need_mb:.1f}MB が空き {free_mb:.1f}MB を超えています"]}
