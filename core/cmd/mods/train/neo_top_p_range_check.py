# 判断: top_p は 0.0 より大きく 1.0 以下を ok とする。範囲外は ValueError ではなく problems に載せて返す。int も数値として受け付けるが bool は数値として扱わない。
import math


# {"責務": "top_p が生成設定として有効な範囲にあるかを確認する", "処理": "数値型を確認し、0.0 より大きく 1.0 以下なら ok、それ以外は problems に「top_p の範囲外」を入れて返す", "引数": {"top_p": "核サンプリングの確率しきい値。float（int も可）"}, "戻り値": "{\"ok\": bool, \"problems\": list[str]} の辞書", "エラー": {"TypeError": "top_p が数値でない、または bool"}}
def neo_top_p_range_check(top_p: float) -> dict:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(top_p, bool) or not isinstance(top_p, (int, float)):
        raise TypeError("top_p は数値で指定してください")
    # NaN は比較が偽になるため範囲外として扱われる
    if math.isnan(top_p) or not (0.0 < top_p <= 1.0):
        return {"ok": False, "problems": ["top_p の範囲外"]}
    return {"ok": True, "problems": []}
