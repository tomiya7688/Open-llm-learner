# 偏差値の計算（U4406）。点数の一覧から平均と標準偏差（母集団）を求め、各人の偏差値を小数第1位（四捨五入）で返す純粋な関数。
# 外部には接続せず、標準ライブラリだけを使う。空の一覧や数でない値は ValueError で止める。
import math
from decimal import Decimal, ROUND_HALF_UP


# {"責務":"点数が有限の数（int または float、bool を除く）であることを確かめる",
#  "処理":["bool を除外する","int でも float でもなければ ValueError にする","nan や inf を除外する","float にして返す"],
#  "引数":{"score":"検査する点数","index":"一覧の位置（エラー文に使う）"},
#  "戻り値":{"float":"検査した点数"},
#  "エラー":{"ValueError":"数でない、bool、nan または inf の場合"},
#  "副作用":{}}
def _check_score(score, index):
    if isinstance(score, bool) or not isinstance(score, (int, float)):
        raise ValueError(f"{index} 番目の点数 {score!r} は数で指定してください")
    value = float(score)
    if not math.isfinite(value):
        raise ValueError(f"{index} 番目の点数 {score!r} は有限の数で指定してください")
    return value


# {"責務":"一つの値を小数第1位（四捨五入）に丸める",
#  "処理":["repr の十進表現を Decimal にする","小数第1位へ ROUND_HALF_UP で丸める","float にして返す"],
#  "引数":{"value":"丸める値"},
#  "戻り値":{"float":"小数第1位に丸めた値"},
#  "エラー":{},
#  "副作用":{}}
def _round_one_decimal(value):
    # repr を経由すると二進の誤差による 0.05 の揺れを避けられる
    return float(Decimal(repr(value)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


# {"責務":"点数の一覧から、各人の偏差値を小数第1位（四捨五入）で求める",
#  "処理":["一覧が list か tuple で、空でないことを確かめる","各点数を検査して float にする","平均と母集団の標準偏差を求める","全員が同じ点数なら 50 を返す","各人について 50 + 10 × (点数 − 平均) ÷ 標準偏差 を求め、小数第1位に丸める"],
#  "引数":{"scores":"点数の list または tuple"},
#  "戻り値":{"list[float]":"入力と同じ順の偏差値の一覧"},
#  "エラー":{"ValueError":"一覧でない、空、または点数が数でない場合"},
#  "副作用":{},
#  "補足":"標準偏差は母集団の式（人数で割る）を使う"}
def deviation_value(scores):
    if not isinstance(scores, (list, tuple)):
        raise ValueError("点数は list か tuple で指定してください")
    if len(scores) == 0:
        raise ValueError("点数が 1 つもありません")
    values = [_check_score(score, i) for i, score in enumerate(scores)]
    # 全員が同じ点数の時は標準偏差が 0 になるので、浮動小数の誤差に頼らず先に判定する
    if all(v == values[0] for v in values):
        return [50.0 for _ in values]
    n = len(values)
    mean = sum(values) / n
    variance = sum((v - mean) ** 2 for v in values) / n
    sd = math.sqrt(variance)
    return [_round_one_decimal(50 + 10 * (v - mean) / sd) for v in values]
