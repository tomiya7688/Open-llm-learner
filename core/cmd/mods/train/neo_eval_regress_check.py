# 判断: 純粋関数。副作用なし。
# 今回の点数が前回より下がったかを検査する（U9044）。外部への通信・保存は行わない。

# 性能低下とみなす下がり幅（点数の差）
_REGRESS_DROP = 0.02


# {"責務":"今回の点数が前回より 0.02 以上低いかを検査する","処理":"両方の型と範囲を確かめ、前回から今回を引いた下がり幅が 0.02 以上なら problems に入れる","引数":"now: float 0〜1 今回の点数, prev: float 0〜1 前回の点数","戻り値":"{\"ok\": bool, \"problems\": [str]}","エラー":"型が違う時は TypeError、範囲外や非数は ValueError"}
def neo_eval_regress_check(now, prev):
    for name, value in (("now", now), ("prev", prev)):
        if not isinstance(value, float):
            raise TypeError(f"{name} は float で指定してください")
        if not (0.0 <= value <= 1.0):
            raise ValueError(f"{name} は 0〜1 の範囲で指定してください")
    # 浮動小数点の誤差で 0.02 を外さないよう、差を 9 桁で丸める
    drop = round(prev - now, 9)
    if drop >= _REGRESS_DROP:
        return {"ok": False, "problems": ["性能が下がった"]}
    return {"ok": True, "problems": []}
