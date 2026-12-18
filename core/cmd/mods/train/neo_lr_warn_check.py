# 判断: 純粋関数。副作用なし。0 以下と非有限値は仕様の範囲外の入力として ValueError とし、1e-2 を超えた値だけを problems に入れる。
# {"責務": "学習率（lr）が 0 より大きく 1e-2 以下かを検査する", "処理": "lr の型と値を確かめ、0 より大きく 1e-2 以下なら ok:true、1e-2 を超えたら ok:false と「学習率が大きい」を返す", "引数": {"lr": "学習率。0 より大きい有限な float（int も可、bool は不可）"}, "戻り値": "ok（bool）と problems（list）を持つ dict", "エラー": {"TypeError": "lr が数値でない、または bool である", "ValueError": "lr が 0 以下、または有限でない"}}
import math


def neo_lr_warn_check(lr: float) -> dict:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(lr, bool) or not isinstance(lr, (int, float)):
        raise TypeError("lr は数値で指定してください")
    # 値の範囲を確認する（NaN と無限大は判定できず、0 以下は学習率として成り立たない）
    if isinstance(lr, float) and not math.isfinite(lr):
        raise ValueError("lr は有限な値である必要があります")
    if lr <= 0:
        raise ValueError("lr は 0 より大きい必要があります")
    # 1e-2 以下なら ok、超えたら警告を返す
    if lr <= 1e-2:
        return {"ok": True, "problems": []}
    return {"ok": False, "problems": ["学習率が大きい"]}
