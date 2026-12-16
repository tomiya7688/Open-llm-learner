# 堆肥の配合（U4819）。総量と材料ごとの配合比から、各材料の重さ（グラム）を求める。
# 外部への通信・ファイル書き込み・GPU は使わない。
# {"責務":{"module":"総量と配合比から各材料の重さを整数のグラムで求める"},
#  "処理":["_check_number: 数値・有限・下限を確かめる","compost_ratio: 材料の配合比の合計で割り、総量に掛けて各材料の重さを求める","余りのグラムは小数部分の大きい材料から一グラムずつ配り、合計を総量に一致させる"],
#  "補足":"仮の決め: 入力は材料名をキーにした配合比の辞書（落ち葉・米ぬか・鶏糞など）と、総量（整数のグラム）。結果も整数のグラムで返し、合計は必ず総量と一致させる（最大剰余法）。"}
import math
from fractions import Fraction


# {"責務":{"_check_number":"値が有限の数値で、下限を満たすかを確かめる"},
#  "処理":["bool と数値以外を拒否する","inf と nan を拒否する","下限より小さい値を拒否する","10 進の文字列から分数を作り、丸めの誤差を避ける"],
#  "引数":{"name":"エラー文に出す項目名","value":"確かめる値","minimum":"許す最小値"},
#  "戻り値":{"Fraction":"確かめた値を正確に表した分数"},
#  "エラー":"数値でない、有限でない、または最小値より小さい時は ValueError"}
def _check_number(name, value, minimum):
    # bool は数値として扱わない（True を 1 と見なさない）
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数値で指定してください")
    if value < minimum:
        raise ValueError(f"{name} は {minimum} 以上で指定してください")
    return Fraction(str(value))


# {"責務":{"compost_ratio":"総量と材料ごとの配合比から各材料の重さ（グラム）を求める"},
#  "処理":["総量が 0 以上の整数か確かめる","材料が一つ以上あるか確かめる","各配合比が 0 以上の数値か確かめる","配合比の合計で割り、総量に掛けて各材料の重さを分数で求める","各材料の切り捨てを求め、余りを小数部分の大きい材料から一グラムずつ配る"],
#  "引数":{"total_g":"総量（整数のグラム）","parts":"材料名をキー、配合比を値にした辞書"},
#  "戻り値":{"dict":"材料名をキー、重さ（整数のグラム）を値にした辞書。値の合計は総量と一致する"},
#  "エラー":"総量が負・整数でない、材料が空、配合比が負・数値でない・有限でない、または配合比の合計が 0 の時は ValueError"}
def compost_ratio(total_g, parts):
    # 総量は整数のグラムだけを受け付ける（小数の端数を別に決めないため）
    if isinstance(total_g, bool) or not isinstance(total_g, int) or total_g < 0:
        raise ValueError("総量は 0 以上の整数のグラムで指定してください")
    if not isinstance(parts, dict) or len(parts) == 0:
        raise ValueError("材料が空です。配合比を一つ以上指定してください")

    ratios = {}
    for name, part in parts.items():
        if not isinstance(name, str) or name == "":
            raise ValueError("材料名は空でない文字列で指定してください")
        ratios[name] = _check_number(f"配合比（{name}）", part, 0)

    ratio_total = sum(ratios.values(), Fraction(0))
    if ratio_total == 0:
        raise ValueError("配合比の合計は 0 より大きくしてください")

    # 各材料の重さを分数で求め、まず切り捨てた整数を入れる
    exact = {name: Fraction(total_g) * ratio / ratio_total for name, ratio in ratios.items()}
    result = {name: math.floor(share) for name, share in exact.items()}

    # 切り捨てで残った余りは、小数部分の大きい材料から一グラムずつ配る（同じ大きさなら先に書いた材料）
    remainder = total_g - sum(result.values())
    order = sorted(exact, key=lambda name: -(exact[name] - result[name]))
    for name in order[:remainder]:
        result[name] += 1
    return result
