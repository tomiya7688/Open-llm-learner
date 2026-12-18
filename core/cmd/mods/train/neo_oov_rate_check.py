# 判断: 純粋関数。副作用なし。
import math


# {"責務": "未知語の割合が許容内かを確認する", "処理": "割合が 0.05 以下なら ok、超えたら problems に「未知語が多い」を入れて返す", "引数": {"rate": "未知語の割合（float または int）。0 以上 1 以下の有限な値"}, "戻り値": "{\"ok\": bool, \"problems\": [str] の辞書}", "エラー": {"TypeError": "rate が数値でない（bool を含む）", "ValueError": "rate が有限でない、または 0 未満・1 より大きい"}}
def neo_oov_rate_check(rate: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(rate, bool) or not isinstance(rate, (int, float)):
        raise TypeError("rate は数値で指定してください")
    # 値の範囲を確認する
    if isinstance(rate, float) and not math.isfinite(rate):
        raise ValueError("rate は有限な値である必要があります")
    if rate < 0 or rate > 1:
        raise ValueError("rate は 0 以上 1 以下である必要があります")
    # 0.05 以下なら問題なし、超えたら理由を一つ入れる
    if rate <= 0.05:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["未知語が多い"]}
