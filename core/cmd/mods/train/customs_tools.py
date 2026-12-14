# 関税の計算の確認（U2305）。課税価格と税率を利用者が引数で渡し、関税額・合計・消費税の確認額を
# Decimal で求める。税率は固定せず、表も持たない。標準ライブラリだけを使う。
# {"責務":{"module":"関税と消費税の確認用の額を計算し、表示用の1行を作る"},
#  "処理":["_to_dec: 数値を検査して Decimal にする","_check_rate: 税率の範囲（0 以上 100 以下）を確かめる","customs_duty: 関税額を円未満切り捨てで求め、合計と表示を返す","consumption_tax_on_total: 税込み課税価格に税率を掛けて円未満切り捨てで返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
from decimal import Decimal, InvalidOperation, ROUND_DOWN

# 税率の下限と上限（パーセント）。この範囲の外は計算しない
RATE_MIN = Decimal("0")
RATE_MAX = Decimal("100")
# 百分率を割る値
PERCENT = Decimal("100")


# {"責務":{"_to_dec":"数値を検査して Decimal にする"},
#  "処理":["bool は数として扱わない","float は repr の文字列から作る（二進の誤差を避ける）","有限でない値を拒否する"],
#  "引数":{"value":"int・float・Decimal・数を表す文字列","name":"エラー文に出す項目名"},
#  "戻り値":"有限の Decimal",
#  "エラー":{"ValueError":"数でない・bool・有限でない（inf や nan）場合"}}
def _to_dec(value, name):
    # bool は int の一種だが、金額・税率としては意味がないので拒否する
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


# {"責務":{"_check_money":"課税価格など金額の値を検査し、0 以上であることを確かめる"},
#  "処理":["_to_dec で Decimal にする","負の値を拒否する"],
#  "引数":{"value":"検査する金額","name":"エラー文に出す項目名"},
#  "戻り値":"0 以上の Decimal",
#  "エラー":{"ValueError":"数でない・負の値の場合"}}
def _check_money(value, name):
    d = _to_dec(value, name)
    # 金額は負にできないので、0 より小さい値は拒否する
    if d < 0:
        raise ValueError(f"{name} は 0 以上で指定してください")
    return d


# {"責務":{"_check_rate":"税率（パーセント）を検査し、0 以上 100 以下であることを確かめる"},
#  "処理":["_to_dec で Decimal にする","0 未満と 100 超を拒否する"],
#  "引数":{"value":"検査する税率（％）","name":"エラー文に出す項目名"},
#  "戻り値":"範囲内の Decimal",
#  "エラー":{"ValueError":"数でない・0 未満・100 超の場合"}}
def _check_rate(value, name):
    d = _to_dec(value, name)
    # 税率は 0％ から 100％ の範囲に限る
    if d < RATE_MIN or d > RATE_MAX:
        raise ValueError(f"{name} は 0 以上 100 以下で指定してください")
    return d


# {"責務":{"_yen":"円未満を切り捨てた金額を返す"},
#  "処理":["ROUND_DOWN で小数点以下を切り捨てる"],
#  "引数":{"value":"円未満を含む金額"},
#  "戻り値":"円未満を切り捨てた Decimal",
#  "エラー":{}}
def _yen(value):
    return value.quantize(Decimal("1"), rounding=ROUND_DOWN)


# {"責務":{"_fmt":"数値を桁区切り付きの文字列にする（末尾の 0 は除く）"},
#  "処理":["normalize で末尾の 0 を除く","桁区切りを付けて固定小数の形で返す"],
#  "引数":{"value":"整形する Decimal"},
#  "戻り値":"表示用の文字列",
#  "エラー":{}}
def _fmt(value):
    # 指数表記（1E+2 など）にならないよう固定小数の形で出す
    return format(value.normalize(), ",f")


# {"責務":{"customs_duty":"課税価格と税率から関税額・合計・表示用の1行を求める"},
#  "処理":["課税価格を 0 以上と検査する","税率を 0 以上 100 以下と検査する","関税額 = 課税価格 × 税率 ÷ 100 を円未満切り捨てする","合計 = 課税価格 + 関税額を求める","利用者が確かめられる1行の表示文を作る"],
#  "引数":{"taxable_value":"課税価格（円、0 以上）","duty_rate_percent":"関税の税率（％、0 以上 100 以下、利用者が入力する値）"},
#  "戻り値":{"duty":"関税額（Decimal、円未満切り捨て）","total":"課税価格と関税額の合計（Decimal）","display":"日本語の1行の表示文"},
#  "副作用":{},
#  "エラー":{"ValueError":"課税価格が負、税率が範囲外、または数でない場合"},
#  "補足":["税率と課税価格は引数で受け、表や既定値は持たない","計算は Decimal で行い、二進の誤差を避ける"]}
def customs_duty(taxable_value, duty_rate_percent):
    # 課税価格と税率を検査する（範囲外は ValueError）
    taxable = _check_money(taxable_value, "課税価格")
    rate = _check_rate(duty_rate_percent, "税率")
    # 関税額を求め、円未満を切り捨てる
    duty = _yen(taxable * rate / PERCENT)
    # 課税価格と関税額の合計
    total = taxable + duty
    # 確かめやすい1行の表示文
    display = (
        f"課税価格 {_fmt(taxable)} 円 × 税率 {_fmt(rate)}％ = "
        f"関税 {_fmt(duty)} 円（円未満切り捨て）、合計 {_fmt(total)} 円"
    )
    return {"duty": duty, "total": total, "display": display}


# {"責務":{"consumption_tax_on_total":"税込み課税価格（課税価格と関税の合計）に対する消費税の確認用の額を求める"},
#  "処理":["課税価格と関税額を 0 以上と検査する","税率を 0 以上 100 以下と検査する","税込み課税価格 = 課税価格 + 関税額を求める","消費税の確認額 = 税込み課税価格 × 税率 ÷ 100 を円未満切り捨てする"],
#  "引数":{"taxable_value":"課税価格（円、0 以上）","duty":"関税額（円、0 以上）","rate_percent":"消費税の税率（％、0 以上 100 以下）"},
#  "戻り値":"消費税の確認用の額（Decimal、円未満切り捨て）",
#  "副作用":{},
#  "エラー":{"ValueError":"課税価格または関税額が負、税率が範囲外、または数でない場合"},
#  "補足":["税率は引数で受け、固定しない","確認用の額であり、申告の税額そのものではないと利用者に伝える"]}
def consumption_tax_on_total(taxable_value, duty, rate_percent):
    # 各値を検査する（範囲外は ValueError）
    taxable = _check_money(taxable_value, "課税価格")
    duty_amount = _check_money(duty, "関税額")
    rate = _check_rate(rate_percent, "税率")
    # 税込み課税価格（課税価格と関税の合計）に税率を掛ける
    base = taxable + duty_amount
    return _yen(base * rate / PERCENT)
