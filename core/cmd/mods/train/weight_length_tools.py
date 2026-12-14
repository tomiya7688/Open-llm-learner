# 尺・寸・間・坪・合・升・貫・匁と SI 単位の相互換算。換算の基準値は冒頭の定数だけに置き、標準ライブラリの Decimal で計算する。
# {"責務":{"module":"日本の伝統単位と SI 単位を相互に換算し、表示用の 1 行を作る"},
#  "処理":["to_metric: 伝統単位の値を SI 単位の値に換算する","from_metric: SI 単位の値を伝統単位に換算する","どちらも結果を小数第3位まで ROUND_HALF_UP で丸める"],
#  "補足":"基準値は曲尺の慣用値などに基づく近似で、法定の換算ではない。1 間四方の 3.3058 m² は参考値として定数に残す。"}
from decimal import Decimal, Context, ROUND_HALF_UP, InvalidOperation

# 基準値（換算の定数）。変更はこの節だけで行う。
SHAKU_MM = Decimal("303.03")  # 1 尺 = 10 寸 = 303.03 mm（曲尺の慣用値 1000/3.3 mm の近似）
SUN_PER_SHAKU = 10  # 1 尺あたりの寸の数
KEN_SHAKU = 6  # 1 間あたりの尺の数
TSUBO_M2 = Decimal("3.30579")  # 1 坪 = 3.30579 m²
KEN_SQUARE_M2 = Decimal("3.3058")  # 1 間四方の換算値（参考値。TSUBO_M2 を小数第4位に丸めた値）
GO_ML = Decimal("180.39")  # 1 合 = 180.39 mL
SHO_GO = 10  # 1 升あたりの合の数
KAN_G = Decimal("3750")  # 1 貫 = 3.75 kg を g で表した値
MON_G = Decimal("3.75")  # 1 匁 = 3.75 g

QUANT = Decimal("0.001")  # 結果の丸め桁（小数第3位）
# 計算用の文脈。丸めは ROUND_HALF_UP に固定し、有効桁は大きな値でも足りるように 60 桁にする。
_CTX = Context(prec=60, rounding=ROUND_HALF_UP)

# 伝統単位から SI 単位への換算表。値は (SI 単位での 1 単位の大きさ, SI 単位の記号)。
_TO_SI = {
    "尺": (SHAKU_MM, "mm"),
    "寸": (SHAKU_MM / SUN_PER_SHAKU, "mm"),
    "間": (SHAKU_MM * KEN_SHAKU / 1000, "m"),
    "坪": (TSUBO_M2, "m²"),
    "合": (GO_ML, "mL"),
    "升": (GO_ML * SHO_GO / 1000, "L"),
    "貫": (KAN_G / 1000, "kg"),
    "匁": (MON_G, "g"),
}

# SI 基準の種類から伝統単位への換算表。値は (SI 基準の記号, 既定の単位, {単位: SI 基準での大きさ})。
_FROM_METRIC = {
    "length_mm": ("mm", "尺", {"尺": SHAKU_MM}),
    "area_m2": ("m²", "坪", {"坪": TSUBO_M2}),
    "volume_ml": ("mL", "合", {"合": GO_ML}),
    "mass_g": ("g", "貫", {"貫": KAN_G, "匁": MON_G}),
}


# {"責務":{"_to_decimal":"入力値を有限で負でない Decimal に直す"},
#  "処理":["bool と数値以外を拒否する","数字の文字列や float を Decimal にする","NaN・無限大・負の値を拒否する"],
#  "引数":{"value":"数値（int・float・Decimal）または数字の文字列"},
#  "戻り値":"有限で 0 以上の Decimal",
#  "エラー":"数値として読めない・bool・NaN や無限大・負の値は ValueError"}
def _to_decimal(value):
    # bool は int の一種だが、数量として意味が無いので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal, str)):
        raise ValueError("換算する値は数値か数字の文字列で渡してください")
    try:
        d = Decimal(str(value).strip())
    except InvalidOperation:
        raise ValueError("数値として読めない値です")
    if not d.is_finite():
        raise ValueError("有限の値ではありません")
    if d < 0:
        raise ValueError("負の値は換算できません")
    return d


# {"責務":{"_fmt":"Decimal を指数表記にせず、桁を保ったまま文字列にする"},
#  "処理":["format の f 指定で小数表記にする"],
#  "引数":{"d":"表示する Decimal"},
#  "戻り値":"小数表記の文字列"}
def _fmt(d):
    return format(d, "f")


# {"責務":{"to_metric":"伝統単位の値を SI 単位の値に換算し、小数第3位まで丸めて返す"},
#  "処理":["unit が換算表にあるか確かめる","value を有限で負でない Decimal にする","基準値を掛けて小数第3位まで ROUND_HALF_UP で丸める","SI 記号と日本語の 1 行を付けて返す"],
#  "引数":{"unit":"尺・寸・間・坪・合・升・貫・匁のいずれか","value":"換算する値（負の値は不可）"},
#  "戻り値":{"value":"換算後の Decimal（小数第3位）","unit":"SI 単位の記号（mm・m・m²・mL・L・kg・g）","display":"例: 1 尺 = 303.030 mm"},
#  "副作用":"なし",
#  "エラー":"未知の単位・負の値・数値でない値・有限でない値は ValueError"}
def to_metric(unit, value):
    if not isinstance(unit, str) or unit not in _TO_SI:
        raise ValueError("未知の単位です: 尺・寸・間・坪・合・升・貫・匁のいずれかを指定してください")
    d = _to_decimal(value)
    factor, si = _TO_SI[unit]
    result = _CTX.quantize(_CTX.multiply(d, factor), QUANT)
    display = f"{_fmt(d)} {unit} = {_fmt(result)} {si}"
    return {"value": result, "unit": si, "display": display}


# {"責務":{"from_metric":"SI 単位の値を伝統単位に換算し、小数第3位まで丸めて返す"},
#  "処理":["kind が換算表にあるか確かめる","unit を省略時は kind の既定の単位にする","unit が kind に対応するか確かめる","value を割って小数第3位まで ROUND_HALF_UP で丸める"],
#  "引数":{"kind":"length_mm・area_m2・volume_ml・mass_g のいずれか","value":"換算する値（負の値は不可）","unit":"省略可。換算先の単位（既定は length_mm は尺、area_m2 は坪、volume_ml は合、mass_g は貫）。mass_g では 匁 も指定できる"},
#  "戻り値":{"value":"換算後の Decimal（小数第3位）","unit":"換算先の伝統単位（例: 尺）","display":"例: 303.03 mm = 1.000 尺"},
#  "副作用":"なし",
#  "エラー":"未知の kind・kind に合わない単位・負の値・数値でない値・有限でない値は ValueError"}
def from_metric(kind, value, unit=None):
    if not isinstance(kind, str) or kind not in _FROM_METRIC:
        raise ValueError("未知の kind です: length_mm・area_m2・volume_ml・mass_g のいずれかを指定してください")
    base, default_unit, targets = _FROM_METRIC[kind]
    if unit is None:
        unit = default_unit
    if not isinstance(unit, str) or unit not in targets:
        raise ValueError(f"kind {kind} には単位 {unit} を使えません")
    d = _to_decimal(value)
    result = _CTX.quantize(_CTX.divide(d, targets[unit]), QUANT)
    display = f"{_fmt(d)} {base} = {_fmt(result)} {unit}"
    return {"value": result, "unit": unit, "display": display}
