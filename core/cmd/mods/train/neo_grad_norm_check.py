# 判断: 勾配ノルムは上限と同じ値を ok とし、上限を超えた時だけ問題にする。bool と有限でない値は拒否する。
import math


# {"責務": "勾配ノルムが上限以下かを判定する", "処理": "型と範囲を検査し、勾配ノルムが上限を超えていれば problems に「勾配が大きすぎる」を入れる", "引数": {"grad_norm": "勾配ノルム（0 以上の有限な数）", "limit": "上限（0 より大きい有限な数）"}, "戻り値": "{\"ok\": 問題が無ければ True, \"problems\": 問題を説明する文字列の列}", "エラー": {"TypeError": "grad_norm または limit が数値でない（bool を含む）", "ValueError": "grad_norm が負または有限でない、limit が 0 以下または有限でない"}}
def neo_grad_norm_check(grad_norm: float, limit: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(grad_norm, bool) or not isinstance(grad_norm, (int, float)):
        raise TypeError("grad_norm は数値で指定してください")
    if isinstance(limit, bool) or not isinstance(limit, (int, float)):
        raise TypeError("limit は数値で指定してください")
    # 値の範囲を確認する
    if not math.isfinite(grad_norm) or grad_norm < 0:
        raise ValueError("grad_norm は 0 以上の有限な値である必要があります")
    if not math.isfinite(limit) or limit <= 0:
        raise ValueError("limit は 0 より大きい有限な値である必要があります")
    # 上限と同じ値は ok とし、超えた時だけ問題にする
    if grad_norm <= limit:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["勾配が大きすぎる"]}
