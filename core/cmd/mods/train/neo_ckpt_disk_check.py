# 判断: 保存容量の判定は「1 件の容量 × 件数」が空き容量以下なら ok とし、超える時は不足量を problems に一行で書く。範囲外の値は ValueError で拒否する。


import math


# {"責務": "チェックポイントを保存件数ぶん置けるかを容量で判定する", "処理": "容量 × 件数 を計算し、空き容量以下なら ok、超えるなら不足を problems に書く", "引数": {"size_gb": "1 件の容量（GB）。0 以上の有限な数", "count": "保存件数。1 以上の int", "free_gb": "空き容量（GB）。0 以上の有限な数"}, "戻り値": {"ok": "置けるなら True、置けないなら False", "problems": "不足を書いた文字列のリスト。ok が True なら空"}, "エラー": {"TypeError": "size_gb または free_gb が数値でない、または count が int でない（bool を含む）", "ValueError": "size_gb または free_gb が負または有限でない、または count が 1 未満"}}
def neo_ckpt_disk_check(size_gb: float, count: int, free_gb: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(size_gb, bool) or not isinstance(size_gb, (int, float)):
        raise TypeError("size_gb は数値で指定してください")
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("count は int で指定してください")
    if isinstance(free_gb, bool) or not isinstance(free_gb, (int, float)):
        raise TypeError("free_gb は数値で指定してください")
    # 値の範囲を確認する
    if not math.isfinite(size_gb) or size_gb < 0:
        raise ValueError("size_gb は 0 以上の有限な値である必要があります")
    if count < 1:
        raise ValueError("count は 1 以上である必要があります")
    if not math.isfinite(free_gb) or free_gb < 0:
        raise ValueError("free_gb は 0 以上の有限な値である必要があります")
    # 必要な合計容量を求めて空き容量と比べる
    need = size_gb * count
    if need <= free_gb:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": [f"必要 {need:.3f}GB が空き {free_gb:.3f}GB を超えています"]}
