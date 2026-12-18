# 判断: 入る件数は割り算の商を切り捨てて求める。結果が 1 未満、または入力が非有限なら ValueError、型違い（bool を含む）は TypeError とする。
import math


# {"責務": "メモリ量に入る学習データの件数を求める", "処理": "memory_gb を per_gb で割り、小数点以下を切り捨てた件数を返す。件数が 1 未満なら ValueError", "引数": {"memory_gb": "使えるメモリ量（GB）。0 より大きい float（int も可、bool は不可）", "per_gb": "1 件あたりのメモリ量（GB）。0 より大きい float（int も可、bool は不可）"}, "戻り値": "入る件数。1 以上の int", "エラー": {"TypeError": "引数が数値でない、または bool", "ValueError": "引数が 0 以下または有限でない、または件数が 1 未満"}}
def neo_batch_fit_pick(memory_gb: float, per_gb: float) -> int:
    # 型を先に確認する（bool は数値として扱わない）
    for name, value in (("memory_gb", memory_gb), ("per_gb", per_gb)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} は数値で指定してください")
    # 値の範囲を確認する
    for name, value in (("memory_gb", memory_gb), ("per_gb", per_gb)):
        if not math.isfinite(value):
            raise ValueError(f"{name} は有限な値である必要があります")
        if value <= 0:
            raise ValueError(f"{name} は 0 より大きい必要があります")
    # 切り捨てた件数を求める
    count = math.floor(memory_gb / per_gb)
    # 1 件も入らない場合は不正として扱う
    if count < 1:
        raise ValueError("メモリに 1 件も入りません")
    return count
