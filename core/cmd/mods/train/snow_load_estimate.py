# 雪の重さの見積もり（U5220）。屋根の面積と積雪の深さと雪の密度から、雪の重さを整数のキログラムで求める。
# 外部への通信・ファイルの読み書きは行わない。
# 判断（仮）: 重さ（トン）は「面積 × 深さ（メートル）× 密度（トン毎立方メートル）」とし、1000 を掛けてキログラムにする。
# 判断（仮）: 密度は設計書の範囲 0.3 から 0.5 を両端含めて許し、範囲外は ValueError にする。
# 判断（仮）: 面積は正の数、深さは 0 以上の数に限る。小数の誤差を避けるため、文字列経由の Decimal で計算し、四捨五入で整数にする。

from decimal import Decimal, ROUND_HALF_UP
import math

# 密度の下限と上限（設計書の範囲）
DENSITY_MIN = 0.3
DENSITY_MAX = 0.5


# {"責務":{"_require_number":"有限の数かを確かめ、下限以上（または正）の値に限る"},
#  "処理":["bool と数値以外を拒否する","有限でない値を拒否する","下限未満を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名","minimum":"許す最小の値","strict":"True なら下限と等しい値を拒否する"},
#  "戻り値":{"value":"確かめた値"},
#  "エラー":"数値でない・有限でない・範囲外の時は ValueError"}
def _require_number(value, name, minimum, strict):
    # bool は数値の部分型だが、長さや密度としては拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name}は有限の数値で指定してください")
    # strict の時は下限を含めず、0 より大きい値に限る
    if value < minimum or (strict and value == minimum):
        raise ValueError(f"{name}は範囲内の値で指定してください")
    return value


# {"責務":{"snow_load_estimate":"屋根の面積と積雪の深さと雪の密度から、雪の重さを整数のキログラムで求める"},
#  "処理":["面積・深さ・密度を数として確かめ、密度は 0.3 から 0.5 の範囲に限る","面積と深さ（センチメートルをメートルに直す）と密度を、文字列経由の Decimal で掛ける","千を掛けてキログラムにし、四捨五入で整数にする"],
#  "引数":{"area_m2":"屋根の面積（平方メートル）、正の数","depth_cm":"積雪の深さ（センチメートル）、0 以上の数","density":"雪の密度（トン毎立方メートル）、0.3 から 0.5 の数"},
#  "戻り値":{"weight_kg":"雪の重さ（キログラム）、整数"},
#  "エラー":"引数が型不正・範囲外の時は ValueError",
#  "補足":["深さが 0 の時は 0 を返す"]}
def snow_load_estimate(area_m2, depth_cm, density):
    # 入力を確かめる
    area = _require_number(area_m2, "屋根の面積", 0, True)
    depth = _require_number(depth_cm, "積雪の深さ", 0, False)
    dens = _require_number(density, "雪の密度", DENSITY_MIN, False)
    if dens > DENSITY_MAX:
        raise ValueError(f"雪の密度は {DENSITY_MIN} から {DENSITY_MAX} の範囲で指定してください")
    # 面積 × 深さ（メートル）× 密度 で、トンの値を求める。千を掛けてキログラムにする
    weight = Decimal(str(area)) * Decimal(str(depth)) / 100 * Decimal(str(dens)) * 1000
    # 四捨五入で整数キログラムにする
    return int(weight.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


# {"責務":{"snow_load_estimate_text":"雪の重さを、表示用の文字列にする"},
#  "処理":["重さを読み、「約 N キログラム」の形の文字列にする"],
#  "引数":{"weight_kg":"snow_load_estimate が返した重さ（キログラム）"},
#  "戻り値":{"text":"「約 N キログラム」の形の文字列"},
#  "エラー":"特になし（重さは snow_load_estimate が作った整数を前提とする）",
#  "補足":["見積もりであることを「約」で示す"]}
def snow_load_estimate_text(weight_kg):
    # 見積もりの表示として、単位の「キログラム」を付ける
    return f"約 {weight_kg} キログラム"
