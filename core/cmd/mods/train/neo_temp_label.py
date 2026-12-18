# 判断: 純粋関数。副作用なし。
import math


# {"責務": "温度（摂氏）を表示用の一行にする", "処理": "小数 1 桁に整えて「NN.N ℃」の形にする", "引数": {"celsius": "温度（摂氏）。-273.15 以上の有限な float または int"}, "戻り値": "表示用の文字列（例: 36.5 ℃）", "エラー": {"TypeError": "celsius が数値でない、または bool である", "ValueError": "celsius が -273.15 未満、または有限でない"}}
def neo_temp_label(celsius: float) -> str:
    # 型を先に確認する（bool は数値として扱わない）
    if isinstance(celsius, bool) or not isinstance(celsius, (int, float)):
        raise TypeError("celsius は数値で指定してください")
    # float の場合は有限であることを確認する（nan と inf を除く）
    if isinstance(celsius, float) and not math.isfinite(celsius):
        raise ValueError("celsius は有限な値である必要があります")
    # 絶対零度（-273.15 ℃）より低い値は物理的に不正なので拒否する
    if celsius < -273.15:
        raise ValueError("celsius は -273.15 以上である必要があります")
    # 小数 1 桁の表示にする
    return f"{celsius:.1f} ℃"
