# 判断: 純粋関数。副作用なし。
import math


# {"責務": "総数と割合から、その割合の件数を求める", "処理": "総数に割合を掛け、四捨五入して int にして返す", "引数": {"total": "総数。0 以上の int（bool は不可）", "ratio": "割合。0 以上 1 以下の float"}, "戻り値": "四捨五入した件数（int）", "エラー": {"TypeError": "total が int でない、または ratio が float でない", "ValueError": "total が 0 未満、または ratio が 0〜1 の範囲外"}}
def neo_data_split_count_text(total: int, ratio: float) -> int:
    # 型を先に確認する（bool は int として扱わない）
    if isinstance(total, bool) or not isinstance(total, int):
        raise TypeError("total は int で指定してください")
    if not isinstance(ratio, float):
        raise TypeError("ratio は float で指定してください")
    # 値の範囲を確認する（NaN は比較が偽になるので範囲外として扱う）
    if total < 0:
        raise ValueError("total は 0 以上である必要があります")
    if not (0.0 <= ratio <= 1.0):
        raise ValueError("ratio は 0 以上 1 以下である必要があります")
    # 0.5 を加えて切り捨て、四捨五入の件数にする
    return math.floor(total * ratio + 0.5)
