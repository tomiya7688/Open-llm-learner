# 一般換算（U2318）。比重による体積と質量の換算、糸の番手（デニール・テックス・英式綿番手）の換算、
# 面積の単位の換算を Decimal で行う。換算係数と基準の値は利用者が引数で渡し、表は持たない。
# 標準ライブラリだけを使う。
# {"責務":{"module":"比重・番手・面積の換算を行い、表示用の文を作る"},
#  "処理":["_to_dec: 数値を検査して Decimal にする","_positive: 0 より大きい有限の数を確かめる","density_to_mass / mass_to_volume: 比重で体積と質量を換算する","denier_to_tex / tex_to_denier: デニールとテックスを換算する","cotton_count_to_tex: 英式綿番手からテックスを求める","area_convert: 辞書の係数で面積の単位を換算する"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

# 1 デニールは 1/9 テックスなので、1 テックスは 9 デニールに当たる。
# 出典: 繊維の番手の定義（テックスは 1000 m の質量（g）、デニールは 9000 m の質量（g））
DENIER_PER_TEX = Decimal("9")

# 英式綿番手（Ne）からテックスを求める定数。1 Ne = 590.5 / Ne テックス
# 出典: 英式綿番手の定義（綿糸の基準長さ 840 ヤードを 1 ポンドとした番手）の換算定数
COTTON_NE_TEX_CONSTANT = Decimal("590.5")

# 質量と体積の表示と丸めの桁（小数第2位）
TWO_PLACES = Decimal("0.01")


# {"責務":{"_to_dec":"数値を検査して Decimal にする"},
#  "処理":["bool は数として扱わない","float は repr の文字列から作る（二進の誤差を避ける）","文字列は Decimal として読み、読めなければ拒否する","有限でない値（inf・nan）を拒否する"],
#  "引数":{"value":"int・float・Decimal・数を表す文字列","name":"エラー文に出す項目名"},
#  "戻り値":"有限の Decimal",
#  "エラー":{"ValueError":"数でない・bool・有限でない値の場合"}}
def _to_dec(value, name):
    # bool は int の一種だが、換算の値としては意味がないので拒否する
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
    # inf・nan は計算に使えないので拒否する
    if not d.is_finite():
        raise ValueError(f"{name} は有限の数で指定してください")
    return d


# {"責務":{"_positive":"値が 0 より大きい有限の数であることを確かめる"},
#  "処理":["_to_dec で Decimal にする","0 以下を拒否する"],
#  "引数":{"value":"検査する値","name":"エラー文に出す項目名"},
#  "戻り値":"0 より大きい Decimal",
#  "エラー":{"ValueError":"数でない・0 以下の場合"}}
def _positive(value, name):
    d = _to_dec(value, name)
    # 体積・比重・番手・面積は 0 以下では意味がないので拒否する
    if d <= 0:
        raise ValueError(f"{name} は 0 より大きい値で指定してください")
    return d


# {"責務":{"_round2":"値を小数第2位まで ROUND_HALF_UP で丸める"},
#  "処理":["quantize で小数第2位にする（五は切り上げ）"],
#  "引数":{"value":"丸める前の Decimal"},
#  "戻り値":"小数第2位の Decimal",
#  "エラー":{}}
def _round2(value):
    return value.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


# {"責務":{"density_to_mass":"体積（L）と比重から質量（kg）を求める"},
#  "処理":["体積と比重を正の数として検査する","体積 × 比重 を質量（kg）とする（水の比重 1 は 1 kg/L）","小数第2位まで ROUND_HALF_UP で丸める"],
#  "引数":{"volume_l":"体積（L）。0 より大きい数","specific_gravity":"比重（水を 1 とする）。0 より大きい数"},
#  "戻り値":{"kg":"質量（kg）の Decimal（小数第2位）","display":"「質量 X kg」の文字列"},
#  "エラー":{"ValueError":"体積・比重が数でない・0 以下の場合"}}
def density_to_mass(volume_l, specific_gravity):
    v = _positive(volume_l, "体積")
    g = _positive(specific_gravity, "比重")
    kg = _round2(v * g)
    return {"kg": kg, "display": f"{format(kg, 'f')} kg"}


# {"責務":{"mass_to_volume":"質量（kg）と比重から体積（L）を求める"},
#  "処理":["質量と比重を正の数として検査する","質量 ÷ 比重 を体積（L）とする","小数第2位まで ROUND_HALF_UP で丸める"],
#  "引数":{"mass_kg":"質量（kg）。0 より大きい数","specific_gravity":"比重（水を 1 とする）。0 より大きい数"},
#  "戻り値":{"l":"体積（L）の Decimal（小数第2位）","display":"「体積 X L」の文字列"},
#  "エラー":{"ValueError":"質量・比重が数でない・0 以下の場合"}}
def mass_to_volume(mass_kg, specific_gravity):
    m = _positive(mass_kg, "質量")
    g = _positive(specific_gravity, "比重")
    liters = _round2(m / g)
    return {"l": liters, "display": f"{format(liters, 'f')} L"}


# {"責務":{"denier_to_tex":"デニールをテックスに換算する"},
#  "処理":["デニールを正の数として検査する","9 で割る（1 デニール = 1/9 テックス）"],
#  "引数":{"denier":"デニール。0 より大きい数"},
#  "戻り値":"テックスの Decimal",
#  "エラー":{"ValueError":"数でない・0 以下の場合"}}
def denier_to_tex(denier):
    d = _positive(denier, "デニール")
    return d / DENIER_PER_TEX


# {"責務":{"tex_to_denier":"テックスをデニールに換算する"},
#  "処理":["テックスを正の数として検査する","9 を掛ける（1 テックス = 9 デニール）"],
#  "引数":{"tex":"テックス。0 より大きい数"},
#  "戻り値":"デニールの Decimal",
#  "エラー":{"ValueError":"数でない・0 以下の場合"}}
def tex_to_denier(tex):
    t = _positive(tex, "テックス")
    return t * DENIER_PER_TEX


# {"責務":{"cotton_count_to_tex":"英式綿番手（Ne）をテックスに換算する"},
#  "処理":["番手を正の数として検査する","590.5 を番手で割ってテックスを求める","小数第2位まで ROUND_HALF_UP で丸める"],
#  "引数":{"count":"英式綿番手（Ne）。0 より大きい数"},
#  "戻り値":"テックスの Decimal（小数第2位）",
#  "エラー":{"ValueError":"数でない・0 以下の場合"}}
def cotton_count_to_tex(count):
    n = _positive(count, "番手")
    return _round2(COTTON_NE_TEX_CONSTANT / n)


# {"責務":{"area_convert":"辞書で与えた係数により、面積の単位を換算する"},
#  "処理":["係数の辞書を検査する（空でない・各係数は正の数）","from と to が辞書にあることを確かめる","値 × 元単位の係数（m²）÷ 先単位の係数（m²）で求める"],
#  "引数":{"value":"換算する値。0 より大きい数","from_unit":"元の単位名（factors のキー）","to_unit":"先の単位名（factors のキー）","factors":"{\"単位名\": 1 単位あたりの m² の数値} の辞書。利用者が入力する"},
#  "戻り値":"換算後の値の Decimal（丸めない）",
#  "エラー":{"ValueError":"係数が空・不正、単位が無い、値が数でない・0 以下の場合"}}
def area_convert(value, from_unit, to_unit, factors):
    # 係数の辞書は空でなく、各係数は正の数でなければならない
    if not isinstance(factors, dict) or not factors:
        raise ValueError("factors は空でない辞書で指定してください")
    dec_factors = {}
    for unit, factor in factors.items():
        dec_factors[unit] = _positive(factor, f"係数（{unit}）")
    # 単位が辞書に無い時は換算できないので拒否する
    if from_unit not in dec_factors:
        raise ValueError(f"元の単位 {from_unit!r} が factors にありません")
    if to_unit not in dec_factors:
        raise ValueError(f"先の単位 {to_unit!r} が factors にありません")
    v = _positive(value, "値")
    # 一度 m² に直してから先の単位に換算する
    square_meters = v * dec_factors[from_unit]
    return square_meters / dec_factors[to_unit]
