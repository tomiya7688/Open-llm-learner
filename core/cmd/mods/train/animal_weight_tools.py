# 動物の体重の換算（U2312）。ポンド・斤・キログラムを相互に換算し、キログラムの値を利用者が渡した帯の表で説明する。
# 換算の基準は 1 lb = 0.45359237 kg、1 斤 = 600 g（日本の慣用値）。帯の表は持たず、引数で受ける。
# 計算は Decimal で行う。標準ライブラリだけを使う。
# {"責務":{"module":"lb・斤・kg の換算と、kg の値の帯による説明を行う"},
#  "処理":["_to_dec: 数値を検査して Decimal にする","_to_nonneg_dec: 負の値を拒否する","_unit_factor: 単位の換算係数（kg への倍率）を引く","to_kilograms: 指定単位の値を kg にする","from_kilograms: kg の値を指定単位にする","_check_bands: 帯の表（空・昇順・label）を検査する","weight_band: kg に当たる最初の帯の label を返す（範囲外は最後の帯）"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation, localcontext

# 1 単位あたりの kg（換算の基準）。lb は国際ポンドの定義、斤は日本の慣用値（600 g）
UNIT_KG = {
    "kg": Decimal("1"),
    "kin": Decimal("0.6"),
    "lb": Decimal("0.45359237"),
}

# 出力の小数の桁（小数第3位）
_QUANT = Decimal("0.001")


# {"責務":{"_to_dec":"数値を検査して Decimal にする"},
#  "処理":["bool は数として扱わない","float は repr の文字列から作る（二進の誤差を避ける）","有限でない値を拒否する"],
#  "引数":{"value":"int・float・Decimal・数を表す文字列","name":"エラー文に出す項目名"},
#  "戻り値":"有限の Decimal",
#  "エラー":{"ValueError":"数でない・bool・有限でない（inf や nan）場合"}}
def _to_dec(value, name):
    # bool は int の一種だが、体重の値としては意味がないので拒否する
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
    # inf・nan は換算や比較に使えないので拒否する
    if not d.is_finite():
        raise ValueError(f"{name} は有限の数で指定してください")
    return d


# {"責務":{"_to_nonneg_dec":"0 以上の有限の数を Decimal にする"},
#  "処理":["_to_dec で数として検査する","負の値を拒否する"],
#  "引数":{"value":"数として扱える値","name":"エラー文に出す項目名"},
#  "戻り値":"0 以上の有限の Decimal",
#  "エラー":{"ValueError":"数でない・bool・有限でない・負の値の場合"}}
def _to_nonneg_dec(value, name):
    d = _to_dec(value, name)
    # 体重は負の値にならないので拒否する
    if d < 0:
        raise ValueError(f"{name} は 0 以上で指定してください")
    return d


# {"責務":{"_unit_factor":"単位の換算係数（1 単位あたりの kg）を引く"},
#  "処理":["UNIT_KG に無い単位を拒否する","換算係数を返す"],
#  "引数":{"unit":"\"lb\"・\"kin\"・\"kg\" のいずれかの文字列"},
#  "戻り値":"1 単位あたりの kg（Decimal）",
#  "エラー":{"ValueError":"未知の単位・文字列でない単位の場合"}}
def _unit_factor(unit):
    # 単位は文字列の完全一致で判定する（大文字や空白の揺れは受けない）
    if not isinstance(unit, str) or unit not in UNIT_KG:
        raise ValueError(f"未知の単位です: {unit!r}（lb・kin・kg のいずれかを指定してください）")
    return UNIT_KG[unit]


# {"責務":{"to_kilograms":"指定単位の体重を kg にする"},
#  "処理":["単位の換算係数を引く","値に換算係数を掛ける","小数第3位まで ROUND_HALF_UP で丸める"],
#  "引数":{"value":"0 以上の数（int・float・Decimal・数を表す文字列）","unit":"\"lb\"・\"kin\"・\"kg\" のいずれか"},
#  "戻り値":"kg の Decimal（小数第3位）",
#  "副作用":{},
#  "エラー":{"ValueError":"未知の単位・負の値・数でない値の場合"}}
def to_kilograms(value, unit):
    # 先に単位と値を検査して、不正な入力で計算しないようにする
    factor = _unit_factor(unit)
    d = _to_nonneg_dec(value, "value")
    with localcontext() as ctx:
        ctx.prec = 50
        kg = d * factor
    return kg.quantize(_QUANT, rounding=ROUND_HALF_UP)


# {"責務":{"from_kilograms":"kg の体重を指定単位にする"},
#  "処理":["単位の換算係数を引く","値を換算係数で割る","小数第3位まで ROUND_HALF_UP で丸める"],
#  "引数":{"value":"0 以上の kg の数（int・float・Decimal・数を表す文字列）","unit":"\"lb\"・\"kin\"・\"kg\" のいずれか"},
#  "戻り値":"指定単位の Decimal（小数第3位）",
#  "副作用":{},
#  "エラー":{"ValueError":"未知の単位・負の値・数でない値の場合"}}
def from_kilograms(value, unit):
    # 先に単位と値を検査して、不正な入力で計算しないようにする
    factor = _unit_factor(unit)
    d = _to_nonneg_dec(value, "value")
    with localcontext() as ctx:
        ctx.prec = 50
        converted = d / factor
    return converted.quantize(_QUANT, rounding=ROUND_HALF_UP)


# {"責務":{"_check_bands":"帯の表を検査し、検査済みの (max_kg, label) の並びを返す"},
#  "処理":["list か tuple であることを確かめる","空の表を拒否する","各帯が dict で max_kg（0 以上の有限の数）と label（空でない文字列）を持つことを確かめる","max_kg が厳密な昇順であることを確かめる"],
#  "引数":{"bands":"[{\"max_kg\": 数値, \"label\": \"説明\"}] の並び（max_kg の昇順）"},
#  "戻り値":"[(Decimal の max_kg, label の文字列), ...]",
#  "副作用":{},
#  "エラー":{"ValueError":"表が空・list でない・帯の形式が不正・label が空・max_kg が昇順でない場合"}}
def _check_bands(bands):
    # 表は list か tuple で受ける
    if not isinstance(bands, (list, tuple)):
        raise ValueError("bands は list で指定してください")
    # 帯が1つもなければ説明できない
    if len(bands) == 0:
        raise ValueError("bands は空にできません")
    checked = []
    for i, band in enumerate(bands):
        if not isinstance(band, dict) or "max_kg" not in band or "label" not in band:
            raise ValueError(f"bands[{i}] は max_kg と label を持つ dict で指定してください")
        max_kg = _to_nonneg_dec(band["max_kg"], f"bands[{i}].max_kg")
        label = band["label"]
        # 説明は空でない文字列に限る（空白だけも空とみなす）
        if not isinstance(label, str) or label.strip() == "":
            raise ValueError(f"bands[{i}].label は空でない文字列で指定してください")
        # 前の帯より大きい値でなければ、表の順序が崩れている
        if checked and max_kg <= checked[-1][0]:
            raise ValueError("bands は max_kg の厳密な昇順で指定してください")
        checked.append((max_kg, label))
    return checked


# {"責務":{"weight_band":"kg の体重に当たる帯の説明を返す"},
#  "処理":["kg を 0 以上の数として検査する","帯の表を検査する","max_kg 以下で最初に当たる帯の label を返す","どの帯にも当たらない値は最後の帯として扱う"],
#  "引数":{"kg":"0 以上の kg の数","bands":"[{\"max_kg\": 数値, \"label\": \"説明\"}] の並び（max_kg の昇順、表は持たない）"},
#  "戻り値":"帯の label の文字列",
#  "副作用":{},
#  "エラー":{"ValueError":"kg が負・数でない、または bands が空・昇順でない・label が空の場合"}}
def weight_band(kg, bands):
    # 値と表を先に検査する
    d = _to_nonneg_dec(kg, "kg")
    checked = _check_bands(bands)
    for max_kg, label in checked:
        # 境界の値は、その帯に含める（max_kg 以下）
        if d <= max_kg:
            return label
    # 最後の帯の max_kg を超える値は、最後の帯として扱う（音量の説明と同じ扱い）
    return checked[-1][1]
