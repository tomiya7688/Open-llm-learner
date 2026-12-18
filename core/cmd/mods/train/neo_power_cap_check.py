# 判断: 消費電力と上限は int も受け付け、bool は TypeError とする。上限は 1 以上、消費電力は 0 以上の仕様どおりに検査し、NaN や無限大は ValueError とする。
import math


# {"責務": "消費電力が電力の上限以下かを判定する", "処理": "watts が cap 以下なら ok を真にし、超えたら problems に「電力の上限超過」を入れる", "引数": {"watts": "消費電力（W。float か int で 0 以上）", "cap": "電力の上限（W。float か int で 1 以上）"}, "戻り値": "ok（真偽値）と problems（文字列のリスト）を持つ辞書", "エラー": {"TypeError": "watts または cap が数値でない（bool を含む）", "ValueError": "watts が負、cap が 1 未満、または有限でない"}}
def neo_power_cap_check(watts: float, cap: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(watts, bool) or not isinstance(watts, (int, float)):
        raise TypeError("watts は数値で指定してください")
    if isinstance(cap, bool) or not isinstance(cap, (int, float)):
        raise TypeError("cap は数値で指定してください")
    # 値の範囲を確認する
    if not math.isfinite(watts) or watts < 0:
        raise ValueError("watts は 0 以上の有限な値である必要があります")
    if not math.isfinite(cap) or cap < 1:
        raise ValueError("cap は 1 以上の有限な値である必要があります")
    # 上限以下なら ok、超えたら問題を 1 件入れる
    if watts <= cap:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["電力の上限超過"]}
