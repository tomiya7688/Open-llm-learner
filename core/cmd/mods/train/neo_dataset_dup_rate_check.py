# 判断: 純粋関数。副作用なし。
import math


# {"責務": "データの重複の割合が多すぎないかを検査する", "処理": "重複の割合が 0.1 以下なら ok とし、超えたら問題「重複が多い」を入れて返す", "引数": {"dup_rate": "重複の割合。0 以上 1 以下の float（int も可、bool は不可）"}, "戻り値": "ok と problems を持つ辞書。problems は問題の文字列の一覧", "エラー": {"TypeError": "dup_rate が数値でない（bool を含む）", "ValueError": "dup_rate が有限でない、または 0 未満・1 超過"}}
def neo_dataset_dup_rate_check(dup_rate: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(dup_rate, bool) or not isinstance(dup_rate, (int, float)):
        raise TypeError("dup_rate は数値で指定してください")
    # 値の範囲を確認する
    if isinstance(dup_rate, float) and not math.isfinite(dup_rate):
        raise ValueError("dup_rate は有限な値である必要があります")
    if dup_rate < 0 or dup_rate > 1:
        raise ValueError("dup_rate は 0 以上 1 以下である必要があります")
    # 0.1 以下なら問題なし
    if dup_rate <= 0.1:
        return {"ok": True, "problems": []}
    # 0.1 を超える重複は問題にする
    return {"ok": False, "problems": ["重複が多い"]}
