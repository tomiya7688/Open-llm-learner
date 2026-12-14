# 網目の寸法の換算（U2402）。インチあたりの目数と線の太さから、ピッチ（中心間距離）と目の内寸を求め、目標の内寸から必要な目数を出す。
# 単位は mm に統一する。インチ入力は呼び出し側で 25.4 を掛けて扱い、このモジュールに単位の変換は入れない。
# 標準ライブラリだけを使い、計算は Decimal で行って二進の誤差を避ける。
from decimal import Decimal, InvalidOperation, ROUND_CEILING

# 1 インチのミリメートル値（国際単位の定義値）
_MM_PER_INCH = Decimal("25.4")

# 必要な目数を切り上げる桁（小数第一位）
_MESH_QUANT = Decimal("0.1")


# {"責務":{"_to_num":"数値を Decimal にし、有限かつ許容される範囲にあるかを確かめる"},
#  "処理":["bool は数として扱わない","float は repr の文字列から作る（二進の誤差を避ける）","文字列は Decimal として読む","有限でない値を拒否する","allow_zero が偽なら 0 以下を拒否し、真なら負の値のみ拒否する"],
#  "引数":{"value":"int・float・Decimal・数を表す文字列","name":"エラー文に出す項目名","allow_zero":"0 を許すかどうか"},
#  "戻り値":"有限の Decimal",
#  "副作用":{},
#  "エラー":{"ValueError":"数でない・bool・有限でない・範囲外の場合"}}
def _to_num(value, name, allow_zero):
    # bool は int の一種だが、網目の寸法としては意味がないので拒否する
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
    # inf・nan は比較に使えないので拒否する
    if not d.is_finite():
        raise ValueError(f"{name} は有限の数で指定してください")
    # 0 を許さない指定のときは 0 以下を、許す指定のときは負の値を拒否する
    if allow_zero:
        if d < 0:
            raise ValueError(f"{name} は 0 以上で指定してください")
    else:
        if d <= 0:
            raise ValueError(f"{name} は正の数で指定してください")
    return d


# {"責務":{"pitch_mm":"インチあたりの目数からピッチ（中心間距離）を mm で求める"},
#  "処理":["目数を正の有限の数として検査する","ピッチ = 25.4 ÷ 目数 を Decimal で計算する","結果を float にして返す"],
#  "引数":{"mesh_per_inch":"1 インチあたりの目数（正の数）"},
#  "戻り値":"ピッチ（mm）の float",
#  "副作用":{},
#  "エラー":{"ValueError":"目数が 0 以下・数でない・有限でない場合"}}
def pitch_mm(mesh_per_inch):
    n = _to_num(mesh_per_inch, "目数", allow_zero=False)
    return float(_MM_PER_INCH / n)


# {"責務":{"opening_mm":"インチあたりの目数と線の太さから目の内寸（mm）を求める"},
#  "処理":["目数を正の数として検査し、線の太さを 0 以上の数として検査する","ピッチを求める","内寸 = ピッチ − 線の太さ を計算する","内寸が 0 以下なら例外にする（線が目の幅を占めてしまうため）"],
#  "引数":{"mesh_per_inch":"1 インチあたりの目数（正の数）","wire_mm":"線の太さ（mm、0 以上）"},
#  "戻り値":"目の内寸（mm）の float（正の値）",
#  "副作用":{},
#  "エラー":{"ValueError":"目数が 0 以下・線の太さが負・内寸が 0 以下・数でない場合"}}
def opening_mm(mesh_per_inch, wire_mm):
    n = _to_num(mesh_per_inch, "目数", allow_zero=False)
    w = _to_num(wire_mm, "線の太さ", allow_zero=True)
    gap = _MM_PER_INCH / n - w
    # 内寸が 0 以下では網の目として成り立たないので拒否する
    if gap <= 0:
        raise ValueError("線の太さがピッチ以上のため、内寸が 0 以下になります")
    return float(gap)


# {"責務":{"mesh_for_opening":"目標の内寸と線の太さから必要な目数を求める"},
#  "処理":["目標の内寸を正の数、線の太さを 0 以上の数として検査する","目数 = 25.4 ÷ (内寸 + 線の太さ) を Decimal で計算する","小数第一位で切り上げる（目標の内寸を下回らないように）"],
#  "引数":{"opening_mm":"目標の内寸（mm、正の数）","wire_mm":"線の太さ（mm、0 以上）"},
#  "戻り値":"必要な目数の float（小数第一位で切り上げ）",
#  "副作用":{},
#  "エラー":{"ValueError":"内寸が 0 以下・線の太さが負・数でない・有限でない場合"}}
def mesh_for_opening(opening_mm, wire_mm):
    o = _to_num(opening_mm, "内寸", allow_zero=False)
    w = _to_num(wire_mm, "線の太さ", allow_zero=True)
    raw = _MM_PER_INCH / (o + w)
    # 切り上げることで、求めた目数の網は目標の内寸以上になる
    return float(raw.quantize(_MESH_QUANT, rounding=ROUND_CEILING))
