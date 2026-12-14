# 活字の級数の換算（U2316）。級（Q）・mm・ポイント（DTP）を相互に換算する。
# 換算結果は小数第2位まで ROUND_HALF_UP で丸める。計算は Decimal で行い、標準ライブラリだけを使う。
"""活字の大きさの換算部品（U2316）。

出典:
- 1 級 = 0.25 mm。日本の写真植字・印刷の慣習で用いる級数（Q）の定義。
- 1 ポイント（DTP）= 0.352778 mm。1/72 インチ（25.4 mm ÷ 72 = 0.352777…mm）の定義を、小数第6位で丸めた値。
  DTP（デスクトップパブリッシング）で用いるポイント（pt）の単位。
"""
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

# 1 級の長さ（mm）。出典は本ファイルの docstring を参照
KYU_MM = Decimal("0.25")

# 1 ポイント（DTP）の長さ（mm）。1/72 インチ（25.4 ÷ 72 mm）を小数第6位で丸めた値
POINT_MM = Decimal("0.352778")

# 出力の小数の桁（小数第2位）
_QUANT = Decimal("0.01")


# {"責務":{"_to_pos_dec":"0 より大きい有限の数を Decimal にする"},
#  "処理":["bool は数として扱わない","float は repr の文字列から作る（二進の誤差を避ける）","文字列は Decimal として読む","有限でない値（inf・nan）と 0 以下を拒否する"],
#  "引数":{"value":"int・float・Decimal・数を表す文字列","name":"エラー文に出す項目名"},
#  "戻り値":"正の有限の Decimal",
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"数でない・bool・有限でない・0 以下の場合"}}
def _to_pos_dec(value, name):
    # bool は int の一種だが、長さとしては意味がないので拒否する
    if isinstance(value, bool):
        raise ValueError(f"{name} は数で指定してください")
    if isinstance(value, Decimal):
        d = value
    elif isinstance(value, int):
        d = Decimal(value)
    elif isinstance(value, float):
        # repr なら 0.1 が 0.1 のまま Decimal になる（二進の誤差が入らない）
        d = Decimal(repr(value))
    elif isinstance(value, str):
        try:
            d = Decimal(value)
        except InvalidOperation:
            raise ValueError(f"{name} を数として読めません") from None
    else:
        raise ValueError(f"{name} は数で指定してください")
    # inf・nan は計算や比較に使えないので拒否する
    if not d.is_finite():
        raise ValueError(f"{name} は有限の数で指定してください")
    # 級数・ポイント・mm は 0 以下を許さない（換算の結果が意味を持たないため）
    if d <= 0:
        raise ValueError(f"{name} は正の数で指定してください")
    return d


# {"責務":{"_fmt":"小数第2位の Decimal を表示用の文字列にする"},
#  "処理":["負の指数表記を避けるため format の f 指定で文字列にする"],
#  "引数":{"d":"表示する Decimal"},
#  "戻り値":"小数第2位までの表示用の文字列",
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{}}
def _fmt(d):
    return format(d, "f")


# {"責務":{"_round":"Decimal を小数第2位まで ROUND_HALF_UP で丸める"},
#  "処理":["_QUANT（0.01）の桁に ROUND_HALF_UP で量子化する"],
#  "引数":{"d":"丸める Decimal"},
#  "戻り値":"小数第2位に丸めた Decimal",
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{}}
def _round(d):
    return d.quantize(_QUANT, rounding=ROUND_HALF_UP)


# {"責務":{"kyu_to_mm":"級数を mm に換算し、表示文を作る"},
#  "処理":["級数を正の有限の数として検査する","級数に KYU_MM を掛けて mm を求める","mm を小数第2位まで丸める","「○級 = ○ mm」の表示文を作る"],
#  "引数":{"kyu":"正の級数（小数可）。int・float・Decimal・数を表す文字列"},
#  "戻り値":{"mm":"換算した mm（小数第2位の Decimal）","display":"表示文（例: 「10級 = 2.50 mm」）"},
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"級数が数でない・bool・有限でない・0 以下の場合"}}
def kyu_to_mm(kyu):
    k = _to_pos_dec(kyu, "級数")
    # 1 級は 0.25 mm なので、級数に掛けて長さを求める
    mm = _round(k * KYU_MM)
    return {"mm": mm, "display": f"{_fmt(k)}級 = {_fmt(mm)} mm"}


# {"責務":{"mm_to_kyu":"mm を級数に換算し、表示文を作る"},
#  "処理":["mm を正の有限の数として検査する","mm を KYU_MM で割って級数を求める","級数を小数第2位まで丸める","「○ mm = ○級」の表示文を作る"],
#  "引数":{"mm":"正の長さ（mm）。int・float・Decimal・数を表す文字列"},
#  "戻り値":{"kyu":"換算した級数（小数第2位の Decimal）","display":"表示文（例: 「2.5 mm = 10.00級」）"},
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"mm が数でない・bool・有限でない・0 以下の場合"}}
def mm_to_kyu(mm):
    m = _to_pos_dec(mm, "mm")
    # 級数は mm を 0.25 で割って求める（割り切れない時は小数第2位で丸める）
    kyu = _round(m / KYU_MM)
    return {"kyu": kyu, "display": f"{_fmt(m)} mm = {_fmt(kyu)}級"}


# {"責務":{"kyu_to_point":"級数をポイント（DTP）に換算し、表示文を作る"},
#  "処理":["級数を正の有限の数として検査する","級数の mm（KYU_MM を掛けたもの）を POINT_MM で割ってポイントを求める","ポイントを小数第2位まで丸める","「○級 = ○ポイント」の表示文を作る"],
#  "引数":{"kyu":"正の級数（小数可）。int・float・Decimal・数を表す文字列"},
#  "戻り値":{"point":"換算したポイント（小数第2位の Decimal）","display":"表示文（例: 「10級 = 7.09 ポイント」）"},
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"級数が数でない・bool・有限でない・0 以下の場合"}}
def kyu_to_point(kyu):
    k = _to_pos_dec(kyu, "級数")
    # 中間の mm は丸めず、ポイントへの換算の結果だけを丸める（誤差を増やさないため）
    point = _round(k * KYU_MM / POINT_MM)
    return {"point": point, "display": f"{_fmt(k)}級 = {_fmt(point)} ポイント"}


# {"責務":{"point_to_kyu":"ポイント（DTP）を級数に換算し、表示文を作る"},
#  "処理":["ポイントを正の有限の数として検査する","ポイントに POINT_MM を掛けて mm を求める","mm を KYU_MM で割って級数を求める","級数を小数第2位まで丸める","「○ポイント = ○級」の表示文を作る"],
#  "引数":{"point":"正のポイント（小数可）。int・float・Decimal・数を表す文字列"},
#  "戻り値":{"kyu":"換算した級数（小数第2位の Decimal）","display":"表示文（例: 「7.09 ポイント = 10.00級」）"},
#  "副作用":{"ファイル":"なし","ネットワーク":"なし"},
#  "エラー":{"ValueError":"ポイントが数でない・bool・有限でない・0 以下の場合"}}
def point_to_kyu(point):
    p = _to_pos_dec(point, "ポイント")
    # 中間の mm は丸めず、級数への換算の結果だけを丸める（誤差を増やさないため）
    kyu = _round(p * POINT_MM / KYU_MM)
    return {"kyu": kyu, "display": f"{_fmt(p)} ポイント = {_fmt(kyu)}級"}
