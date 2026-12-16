# 綿の重さ（U4823）。掛け布団の縦・横と綿の密度から、綿の重さ（キログラム）を計算する純粋な関数。
# 判断の記録（設計書に無い値を仮に決めた点）:
#   - 寸法はセンチメートルの正の数を受け付ける。0 以下は ValueError にする。
#   - 密度はグラム毎平方メートルで、0 は「綿なし」として許し、負の値は ValueError にする。
#   - 結果は設計書どおり小数第二位に丸める（四捨五入）。
#   - 真偽値・非有限の値は型の誤りとして ValueError にする。
# {"責務":{"module":"掛け布団の寸法と綿の密度から綿の重さを計算する"}}

import math


# 数値を検査する。真偽値・非数・非有限の値は ValueError を送出する。
# {"責務":{"_require_number":"有限の実数だけを通す"},"処理":"bool と非数を除外し、無限大・NaN を拒否する","引数":{"value":"検査する値","name":"エラー文に出す引数名"},"戻り値":"なし（不正なら例外）","エラー":"ValueError","副作用":"なし"}
def _require_number(value, name):
    # 真偽値は数として扱わないので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数で指定してください")


# 掛け布団の縦・横と綿の密度から、綿の重さをキログラムで返す。
# {"責務":{"quilt_batting_weight":"掛け布団の面積と綿の密度から綿の重さ（キログラム）を求める"},"処理":"寸法（センチメートル）を平方メートルに直し、密度（グラム毎平方メートル）を掛けてキログラムに直し、小数第二位に丸める","引数":{"length_cm":"縦の長さ（センチメートル、0 より大きい）","width_cm":"横の長さ（センチメートル、0 より大きい）","density_g_per_m2":"綿の密度（グラム毎平方メートル、0 以上）"},"戻り値":"綿の重さ（キログラム、小数第二位に丸めた数）","エラー":"引数が数でない、寸法が 0 以下、密度が負、または非有限なら ValueError","副作用":"なし"}
def quilt_batting_weight(length_cm, width_cm, density_g_per_m2):
    _require_number(length_cm, "縦")
    _require_number(width_cm, "横")
    _require_number(density_g_per_m2, "密度")
    if length_cm <= 0 or width_cm <= 0:
        raise ValueError("寸法は 0 より大きい数で指定してください")
    if density_g_per_m2 < 0:
        raise ValueError("密度は 0 以上で指定してください")
    # 1 平方メートルは 100 センチメートル四方
    area_m2 = (length_cm / 100) * (width_cm / 100)
    # 面積に密度を掛けてグラム、さらにキログラムに直す
    kg = area_m2 * density_g_per_m2 / 1000
    return round(kg, 2)
