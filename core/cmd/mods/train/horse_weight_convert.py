# 馬の体重の単位換算（P927）。kg・貫・ポンドを相互に換算し、結果を小数第3位の文字列で返す。
# 換算の基準は 1 貫 = 3.75 kg、1 lb = 0.45359237 kg。計算は Decimal で行い、丸めは最後に1回だけ行う。
# 標準ライブラリだけを使い、外部への接続や副作用はない。
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation, localcontext

# 1 単位あたりの kg（換算の基準）
_KG_PER_UNIT = {
    "kg": Decimal("1"),
    "kan": Decimal("3.75"),
    "lb": Decimal("0.45359237"),
}

# 出力の小数の桁（小数第3位）
_QUANT = Decimal("0.001")

# 中間計算の有効桁数（丸め誤差を避けるため十分に大きくする）
_PREC = 50


# {"責務":"数値を検査して Decimal にする",
#  "処理":["bool は拒否する","int・Decimal はそのまま使う","float は repr の文字列から作り、二進の誤差を避ける","str など他の型は拒否する","inf・nan を拒否する"],
#  "引数":{"value":"換算する値（int・float・Decimal）","name":"エラー文に出す項目名"},
#  "戻り値":"有限の Decimal",
#  "エラー":"数でない・bool・有限でない場合に ValueError"}
def _to_decimal(value, name):
    # bool は int の一種だが、体重の値としては意味がないので拒否する
    if isinstance(value, bool):
        raise ValueError(f"{name} は数で指定してください（bool は使えません）")
    if isinstance(value, Decimal):
        d = value
    elif isinstance(value, int):
        d = Decimal(value)
    elif isinstance(value, float):
        # repr なら 0.1 が 0.1 のまま Decimal になる
        try:
            d = Decimal(repr(value))
        except InvalidOperation:
            raise ValueError(f"{name} を数として読めません") from None
    else:
        raise ValueError(f"{name} は数（int・float・Decimal）で指定してください")
    # inf・nan は換算に使えないので拒否する
    if not d.is_finite():
        raise ValueError(f"{name} は有限の数で指定してください")
    return d


# {"責務":"0 以上の有限の数を Decimal にする",
#  "処理":["_to_decimal で数として検査する","負の値を拒否する"],
#  "引数":{"value":"換算する値","name":"エラー文に出す項目名"},
#  "戻り値":"0 以上の有限の Decimal",
#  "エラー":"数でない・bool・有限でない・負の値の場合に ValueError"}
def _to_nonneg_decimal(value, name):
    d = _to_decimal(value, name)
    # 体重は負の値にならないので拒否する
    if d < 0:
        raise ValueError(f"{name} は 0 以上で指定してください")
    return d


# {"責務":"単位名を検査して kg の換算係数を返す",
#  "処理":["単位名が kg・kan・lb のいずれかか調べる","該当しなければ ValueError にする"],
#  "引数":{"unit":"単位名（\"kg\"・\"kan\"・\"lb\"）","name":"エラー文に出す項目名"},
#  "戻り値":"1 単位あたりの kg（Decimal）",
#  "エラー":"未知の単位・文字列でない単位の場合に ValueError"}
def _kg_per_unit(unit, name):
    if not isinstance(unit, str) or unit not in _KG_PER_UNIT:
        raise ValueError(f"{name} は \"kg\"・\"kan\"・\"lb\" のいずれかで指定してください")
    return _KG_PER_UNIT[unit]


# {"責務":"Decimal の結果を小数第3位で丸めて文字列にする",
#  "処理":["_PREC 桁の文脈で ROUND_HALF_UP により小数第3位へ丸める","0 になった場合は符号を除いて \"0.000\" にする","文字列にして返す"],
#  "引数":{"value":"丸める前の Decimal"},
#  "戻り値":"小数第3位の文字列（例: \"3.750\"）",
#  "エラー":"桁あふれなどで丸めできない場合に ValueError（通常は起きない）"}
def _round_to_str(value):
    try:
        with localcontext() as ctx:
            ctx.prec = _PREC
            quantized = value.quantize(_QUANT, rounding=ROUND_HALF_UP)
    except InvalidOperation:
        raise ValueError("換算結果を丸められません") from None
    # -0.000 を避けて、0 は符号なしで返す
    if quantized == 0:
        return "0.000"
    return str(quantized)


# {"責務":"kg の値を貫に換算する",
#  "処理":["_to_nonneg_decimal で kg を検査する","kg を 3.75 で割る","_round_to_str で小数第3位にする"],
#  "引数":{"kg":"体重（kg）。int・float・Decimal。0 以上"},
#  "戻り値":"貫の値（小数第3位の文字列）",
#  "エラー":"数でない・bool・有限でない・負の値の場合に ValueError"}
def kg_to_kan(kg):
    value = _to_nonneg_decimal(kg, "kg")
    with localcontext() as ctx:
        ctx.prec = _PREC
        result = value / _KG_PER_UNIT["kan"]
    return _round_to_str(result)


# {"責務":"貫の値を kg に換算する",
#  "処理":["_to_nonneg_decimal で貫を検査する","貫に 3.75 を掛ける","_round_to_str で小数第3位にする"],
#  "引数":{"kan":"体重（貫）。int・float・Decimal。0 以上"},
#  "戻り値":"kg の値（小数第3位の文字列）",
#  "エラー":"数でない・bool・有限でない・負の値の場合に ValueError"}
def kan_to_kg(kan):
    value = _to_nonneg_decimal(kan, "貫")
    with localcontext() as ctx:
        ctx.prec = _PREC
        result = value * _KG_PER_UNIT["kan"]
    return _round_to_str(result)


# {"責務":"kg の値をポンドに換算する",
#  "処理":["_to_nonneg_decimal で kg を検査する","kg を 0.45359237 で割る","_round_to_str で小数第3位にする"],
#  "引数":{"kg":"体重（kg）。int・float・Decimal。0 以上"},
#  "戻り値":"ポンドの値（小数第3位の文字列）",
#  "エラー":"数でない・bool・有限でない・負の値の場合に ValueError"}
def kg_to_lb(kg):
    value = _to_nonneg_decimal(kg, "kg")
    with localcontext() as ctx:
        ctx.prec = _PREC
        result = value / _KG_PER_UNIT["lb"]
    return _round_to_str(result)


# {"責務":"ポンドの値を kg に換算する",
#  "処理":["_to_nonneg_decimal でポンドを検査する","ポンドに 0.45359237 を掛ける","_round_to_str で小数第3位にする"],
#  "引数":{"lb":"体重（ポンド）。int・float・Decimal。0 以上"},
#  "戻り値":"kg の値（小数第3位の文字列）",
#  "エラー":"数でない・bool・有限でない・負の値の場合に ValueError"}
def lb_to_kg(lb):
    value = _to_nonneg_decimal(lb, "lb")
    with localcontext() as ctx:
        ctx.prec = _PREC
        result = value * _KG_PER_UNIT["lb"]
    return _round_to_str(result)


# {"責務":"指定した単位の値を別の単位に換算する",
#  "処理":["value を検査する","unit_from・unit_to を検査して kg の係数を引く","value を kg に直してから目的の単位で割る（丸めは最後の1回）","_round_to_str で小数第3位にする"],
#  "引数":{"value":"換算する値。int・float・Decimal。0 以上","unit_from":"元の単位（\"kg\"・\"kan\"・\"lb\"）","unit_to":"換算先の単位（\"kg\"・\"kan\"・\"lb\"）"},
#  "戻り値":"換算後の値（小数第3位の文字列）",
#  "エラー":"数でない・bool・有限でない・負の値、未知の単位の場合に ValueError"}
def convert(value, unit_from, unit_to):
    number = _to_nonneg_decimal(value, "値")
    factor_from = _kg_per_unit(unit_from, "unit_from")
    factor_to = _kg_per_unit(unit_to, "unit_to")
    with localcontext() as ctx:
        ctx.prec = _PREC
        # 元の単位から kg へ直し、換算先の単位で割る（中間で丸めない）
        result = number * factor_from / factor_to
    return _round_to_str(result)
