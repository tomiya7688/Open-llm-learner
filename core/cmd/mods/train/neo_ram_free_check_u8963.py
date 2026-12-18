# 判断: 純粋関数。副作用なし。
import math


# {"責務": "空きメモリが必要量以上かを判定する", "処理": "free_gb が required_gb 以上なら ok、足りなければ問題を 1 件入れて返す", "引数": {"free_gb": "空きメモリ（GB）。0 以上の float（int も可）", "required_gb": "必要量（GB）。0 以上の float（int も可）"}, "戻り値": "{ok: bool, problems: 文字列のリスト} の辞書", "エラー": {"TypeError": "引数が数値でない（bool を含む）", "ValueError": "引数が負または有限でない"}}
def ram_free_check_u8963(free_gb: float, required_gb: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(free_gb, bool) or not isinstance(free_gb, (int, float)):
        raise TypeError("free_gb は数値で指定してください")
    if isinstance(required_gb, bool) or not isinstance(required_gb, (int, float)):
        raise TypeError("required_gb は数値で指定してください")
    # 値の範囲を確認する（有限かつ 0 以上）
    if not math.isfinite(free_gb) or free_gb < 0:
        raise ValueError("free_gb は 0 以上の有限な値である必要があります")
    if not math.isfinite(required_gb) or required_gb < 0:
        raise ValueError("required_gb は 0 以上の有限な値である必要があります")
    # 空きメモリが必要量に届くかを判定する
    if free_gb >= required_gb:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["メモリが不足"]}
