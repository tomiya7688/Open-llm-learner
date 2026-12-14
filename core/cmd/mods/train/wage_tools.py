# 時給・残業代の計算（U2319）。時給と割増の対象時間から通常分・割増分・合計を求め、月給と所定労働時間から時給を求める。
# 割増率は利用者が入力する値で、法定の率は持たない。金額は円未満を ROUND_DOWN で切り捨てる。計算は Decimal で行い、標準ライブラリだけを使う。
# {"責務":{"module":"時給と割増の対象時間から残業代の内訳を求め、月給から時給を求める"},
#  "処理":["_to_dec: 数値を検査して Decimal にする","_to_nonneg_dec: 0 以上の有限の数を要求する","_check_premium: 割増率が 0 以上 200 以下か検査する","overtime_pay: 通常分・割増分・合計を円未満切り捨てで求め、表示文を作る","hourly_from_monthly: 月給を所定労働時間で割り、円未満を切り捨てる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
from decimal import ROUND_DOWN, Decimal, InvalidOperation

# 出力の金額の単位（円未満を切り捨てる）
_YEN = Decimal("1")

# 割増率の上限（％）。利用者入力の範囲を示す値
_PREMIUM_MAX = Decimal("200")

# 表示文に必ず入れる注意書き（法定の率は持たず、最新の基準は利用者が確認する）
_NOTICE = "法定の割増率は利用者の入力値を使っています。最新の基準は労働基準の案内で確認してください"


# {"責務":{"_to_dec":"数値を検査して Decimal にする"},
#  "処理":["bool は数として扱わない","float は repr の文字列から作る（二進の誤差を避ける）","有限でない値を拒否する"],
#  "引数":{"value":"int・float・Decimal・数を表す文字列","name":"エラー文に出す項目名"},
#  "戻り値":"有限の Decimal",
#  "エラー":{"ValueError":"数でない・bool・有限でない（inf や nan）場合"}}
def _to_dec(value, name):
    # bool は int の一種だが、金額や時間としては意味がないので拒否する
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
    return d


# {"責務":{"_to_nonneg_dec":"0 以上の有限の数を Decimal にする"},
#  "処理":["_to_dec で数として検査する","負の値を拒否する"],
#  "引数":{"value":"数として扱える値","name":"エラー文に出す項目名"},
#  "戻り値":"0 以上の有限の Decimal",
#  "エラー":{"ValueError":"数でない・bool・有限でない・負の場合"}}
def _to_nonneg_dec(value, name):
    d = _to_dec(value, name)
    # 金額・時間は負にならない
    if d < 0:
        raise ValueError(f"{name} は 0 以上で指定してください")
    return d


# {"責務":{"_check_premium":"割増率が 0 以上 200 以下の数か検査する"},
#  "処理":["_to_nonneg_dec で数として検査する","200 を超える値を拒否する"],
#  "引数":{"premium_percent":"割増率（％）"},
#  "戻り値":"検査済みの Decimal",
#  "エラー":{"ValueError":"数でない・負・200 を超える場合"}}
def _check_premium(premium_percent):
    p = _to_nonneg_dec(premium_percent, "割増率")
    # 割増率の範囲は利用者入力の上限で決める
    if p > _PREMIUM_MAX:
        raise ValueError("割増率は 0 以上 200 以下で指定してください")
    return p


# {"責務":{"overtime_pay":"時給・割増の対象時間・割増率から、通常分・割増分・合計を円未満切り捨てで求める"},
#  "処理":["時給・時間・割増率を検査する","通常分を時給×時間で求め、円未満を切り捨てる","割増分を時給×割増率÷100×時間で求め、円未満を切り捨てる","合計を通常分と割増分の和にする","利用者入力の割増率であることを示す表示文を作る"],
#  "引数":{"hourly_wage":"時給（円、0 以上）","hours":"割増の対象時間（0 以上）","premium_percent":"割増率（％、0 以上 200 以下。利用者が入力する）"},
#  "戻り値":{"base":"通常分（円、int）","premium":"割増分（円、int）","total":"合計（円、int）","display":"日本語の1行の表示文（注意書きを含む）"},
#  "エラー":{"ValueError":"時給・時間が負や不正な値、割増率が 0 から 200 の範囲外の場合"}}
def overtime_pay(hourly_wage, hours, premium_percent):
    wage = _to_nonneg_dec(hourly_wage, "時給")
    hrs = _to_nonneg_dec(hours, "割増の対象時間")
    rate = _check_premium(premium_percent)

    # 通常分は時給 × 時間を円未満切り捨てにする
    base = (wage * hrs).quantize(_YEN, rounding=ROUND_DOWN)
    # 割増分は時給 × 割増率 ÷ 100 × 時間を円未満切り捨てにする
    premium = (wage * rate / Decimal("100") * hrs).quantize(_YEN, rounding=ROUND_DOWN)
    # 合計は切り捨て済みの二つの和にして、表示と内訳が必ず一致するようにする
    total = base + premium

    display = (
        f"通常分 {int(base)} 円、割増分 {int(premium)} 円（割増率 {rate.normalize():f}％）、"
        f"合計 {int(total)} 円。{_NOTICE}。"
    )
    return {"base": int(base), "premium": int(premium), "total": int(total), "display": display}


# {"責務":{"hourly_from_monthly":"月給を所定労働時間で割り、時給を円未満切り捨てで求める"},
#  "処理":["月給を 0 以上、所定労働時間を 0 より大きい値として検査する","月給 ÷ 所定労働時間を求める","円未満を ROUND_DOWN で切り捨てる"],
#  "引数":{"monthly_pay":"月給（円、0 以上）","monthly_hours":"月の所定労働時間（0 より大きい）"},
#  "戻り値":"時給（円、int）",
#  "エラー":{"ValueError":"月給が負や不正な値、所定労働時間が 0 以下や不正な値の場合"}}
def hourly_from_monthly(monthly_pay, monthly_hours):
    pay = _to_nonneg_dec(monthly_pay, "月給")
    hrs = _to_dec(monthly_hours, "月の所定労働時間")
    # 所定労働時間 0 は割り算ができないため拒否する
    if hrs <= 0:
        raise ValueError("月の所定労働時間は 0 より大きい数で指定してください")
    # 円未満は切り捨てて時給にする
    return int((pay / hrs).quantize(_YEN, rounding=ROUND_DOWN))
