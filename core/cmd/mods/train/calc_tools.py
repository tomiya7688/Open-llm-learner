# 計算部品（U2201）。割り勘・税込と税抜・割引・原価と利益・家計の収支・年金・社会保険料・
# 所得税（速算表）・通貨換算・有効数字・分量の換算・路線価・材積・寄付金の集計・当番の割り当てを、
# 標準ライブラリだけで計算する。税率・換算率・表は呼び出し側が引数で渡し、この中には固定しない。
# {"責務":{"module":"家計や税の計算を、引数で受けた率と表で行い、内訳と表示用の文字列を返す"},
#  "処理":["_to_dec: 数値を検査して Decimal にする","_round_to: 端数の扱い（切り捨て・切り上げ・四捨五入）と単位で丸める","各関数: 入力を検査し、計算の内訳を dict で返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import random
from decimal import Decimal, InvalidOperation, ROUND_DOWN, ROUND_HALF_UP, ROUND_UP

# 端数の扱いの名前と Decimal の丸め方の対応（負の数は絶対値の側で丸める日本の慣習に合わせる）
ROUNDING_MODES = {
    "切り捨て": ROUND_DOWN,
    "切り上げ": ROUND_UP,
    "四捨五入": ROUND_HALF_UP,
}


# {"責務":{"_to_dec":"数値を検査して Decimal にする"},
#  "処理":["bool は数として扱わない","float は repr の文字列から作る（二進の誤差を避ける）","有限でない値を拒否する"],
#  "引数":{"value":"int・float・Decimal・数を表す文字列","name":"エラー文に出す項目名"},
#  "戻り値":"有限の Decimal",
#  "エラー":{"ValueError":"数でない・bool・有限でない（inf や nan）場合"}}
def _to_dec(value, name):
    # bool は int の一種だが、数量としては意味がないので拒否する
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


# {"責務":{"_dec_check":"数値を検査し、下限・上限・下限の不等号を確かめる"},
#  "処理":["_to_dec で Decimal にする","minimum と strict で下限を確かめる","maximum で上限を確かめる"],
#  "引数":{"value":"検査する値","name":"エラー文に出す項目名","minimum":"下限（省略可）","strict":"true なら下限を含まない（より大きい）","maximum":"上限（省略可）"},
#  "戻り値":"検査を通った Decimal",
#  "エラー":{"ValueError":"下限・上限の範囲を外れる場合"}}
def _dec_check(value, name, minimum=None, strict=False, maximum=None):
    d = _to_dec(value, name)
    if minimum is not None:
        # strict のときは下限の値そのものも拒否する
        if d < minimum or (strict and d == minimum):
            op = "より大きく" if strict else "以上"
            raise ValueError(f"{name} は {minimum} {op}にしてください")
    if maximum is not None and d > maximum:
        raise ValueError(f"{name} は {maximum} 以下にしてください")
    return d


# {"責務":{"_to_int":"整数を検査し、下限を確かめる"},
#  "処理":["bool と整数以外を拒否する","minimum より小さい値を拒否する"],
#  "引数":{"value":"検査する値","name":"エラー文に出す項目名","minimum":"下限"},
#  "戻り値":"検査を通った int",
#  "エラー":{"ValueError":"整数でない・下限より小さい場合"}}
def _to_int(value, name, minimum):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください")
    if value < minimum:
        raise ValueError(f"{name} は {minimum} 以上にしてください")
    return value


# {"責務":{"_round_to":"値を単位の整数倍に、指定の端数の扱いで丸める"},
#  "処理":["端数の扱いの名前を検査する","単位が 0 より大きいかを検査する","値を単位で割って整数に丸め、単位を掛け直す"],
#  "引数":{"value":"丸める値（Decimal）","mode":"切り捨て・切り上げ・四捨五入のいずれか","unit":"丸める単位（正の Decimal、既定は 1）"},
#  "戻り値":"単位の整数倍の Decimal",
#  "エラー":{"ValueError":"端数の扱いが不明、または単位が 0 以下の場合"}}
def _round_to(value, mode, unit=Decimal(1)):
    if mode not in ROUNDING_MODES:
        raise ValueError("端数の扱いは 切り捨て・切り上げ・四捨五入 のいずれかです")
    if unit <= 0:
        raise ValueError("丸める単位は 0 より大きくしてください")
    # 単位で割って整数に丸め、単位を掛けて元の桁に戻す
    return (value / unit).to_integral_value(rounding=ROUNDING_MODES[mode]) * unit


# {"責務":{"_yen":"金額を表示用の文字列（円記号と桁区切り）にする"},
#  "処理":["整数の円に丸めて桁区切りの文字列にする","負の金額は符号を円記号の前に付ける"],
#  "引数":{"value":"金額（Decimal）"},
#  "戻り値":"例: ¥1,234 や -¥500"}
def _yen(value):
    # 表示は円の整数に四捨五入する（小数の円は表示しない）
    whole = value.to_integral_value(rounding=ROUND_HALF_UP)
    if whole < 0:
        return "-¥" + format(-whole, ",f")
    return "¥" + format(whole, ",f")


# {"責務":{"split_bill":"合計金額を人数で割り、一人分を端数の扱いで決める（割り勘）"},
#  "処理":["合計と人数を検査する","一人分を端数の扱いと単位で丸める","丸めた一人分と合計の差額を返す（差額は幹事などが調整する）"],
#  "引数":{"total":"合計金額","people":"人数（1 以上の整数）","mode":"端数の扱い（切り捨て・切り上げ・四捨五入）","unit":"丸める単位（円、既定は 1）"},
#  "戻り値":{"人数":"人数","一人分":"丸めた一人分の金額","差額":"合計 - 一人分 × 人数（調整が要る額）","表示":"説明の文字列"},
#  "エラー":{"ValueError":"合計が負、人数が 1 未満、端数の扱いや単位が不正な場合"},
#  "補足":["差額は一人ずつに振らず、返して見せる（利用者が決める）"]}
def split_bill(total, people, mode="四捨五入", unit=1):
    amount = _dec_check(total, "合計金額", minimum=0)
    count = _to_int(people, "人数", 1)
    unit_dec = _dec_check(unit, "丸める単位", strict=True, minimum=0)
    # 一人分を求めてから丸める
    per = _round_to(amount / count, mode, unit_dec)
    # 丸めた一人分を人数分足したときの、合計との差
    diff = amount - per * count
    text = f"一人 {_yen(per)}（合計との差額 {_yen(diff)}）"
    return {"人数": count, "一人分": per, "差額": diff, "表示": text}


# {"責務":{"_tax_result":"税抜・税額・税込の内訳をまとめる（税込と税抜の計算で共通）"},
#  "処理":["税額を税込から税抜を引いて求める","内訳の dict にまとめる"],
#  "引数":{"excl":"税抜価格","rate":"税率（小数。0.10 は 10%）","incl":"税込価格"},
#  "戻り値":{"税抜":"税抜価格","税率":"税率","税額":"税込 - 税抜","税込":"税込価格","表示":"説明の文字列"},
#  "エラー":{},
#  "補足":["税率は呼び出し側が引数で渡す（この関数は固定の税率を持たない）"]}
def _tax_result(excl, rate, incl):
    tax = incl - excl
    text = f"税抜 {_yen(excl)} + 税 {_yen(tax)} = 税込 {_yen(incl)}"
    return {"税抜": excl, "税率": rate, "税額": tax, "税込": incl, "表示": text}


# {"責務":{"tax_included":"税抜価格から税込価格を求める"},
#  "処理":["価格と税率を検査する","税抜 × (1 + 税率) を端数の扱いと単位で丸める","内訳を返す"],
#  "引数":{"price":"税抜価格（0 以上）","rate":"税率（小数。0 以上）","mode":"端数の扱い","unit":"丸める単位（円）"},
#  "戻り値":"税抜・税率・税額・税込・表示を含む dict（_tax_result と同じ形）",
#  "エラー":{"ValueError":"価格や税率が負、端数の扱いや単位が不正な場合"}}
def tax_included(price, rate, mode="四捨五入", unit=1):
    excl = _dec_check(price, "税抜価格", minimum=0)
    tax_rate = _dec_check(rate, "税率", minimum=0)
    unit_dec = _dec_check(unit, "丸める単位", strict=True, minimum=0)
    incl = _round_to(excl * (1 + tax_rate), mode, unit_dec)
    return _tax_result(excl, tax_rate, incl)


# {"責務":{"tax_excluded":"税込価格から税抜価格を求める（税込から税額を取り除く）"},
#  "処理":["価格と税率を検査する","税込 ÷ (1 + 税率) を端数の扱いと単位で丸める","税額を税込から税抜を引いて内訳を返す"],
#  "引数":{"price_incl":"税込価格（0 以上）","rate":"税率（小数。0 以上）","mode":"端数の扱い","unit":"丸める単位（円）"},
#  "戻り値":"税抜・税率・税額・税込・表示を含む dict（_tax_result と同じ形）",
#  "エラー":{"ValueError":"価格や税率が負、端数の扱いや単位が不正な場合"}}
def tax_excluded(price_incl, rate, mode="四捨五入", unit=1):
    incl = _dec_check(price_incl, "税込価格", minimum=0)
    tax_rate = _dec_check(rate, "税率", minimum=0)
    unit_dec = _dec_check(unit, "丸める単位", strict=True, minimum=0)
    excl = _round_to(incl / (1 + tax_rate), mode, unit_dec)
    return _tax_result(excl, tax_rate, incl)


# {"責務":{"discount_price":"割引率を使って割引後の価格を求める"},
#  "処理":["価格と割引率（0 から 1）を検査する","価格 × (1 - 割引率) を端数の扱いと単位で丸める","割引額を割引前から割引後を引いて求める"],
#  "引数":{"price":"割引前の価格（0 以上）","rate":"割引率（小数。0 から 1）","mode":"端数の扱い","unit":"丸める単位（円）"},
#  "戻り値":{"割引前":"割引前の価格","割引率":"割引率","割引額":"割引前 - 割引後","割引後":"割引後の価格","表示":"説明の文字列"},
#  "エラー":{"ValueError":"価格が負、割引率が 0 から 1 の外、端数の扱いや単位が不正な場合"}}
def discount_price(price, rate, mode="四捨五入", unit=1):
    before = _dec_check(price, "割引前の価格", minimum=0)
    disc = _dec_check(rate, "割引率", minimum=0, maximum=1)
    unit_dec = _dec_check(unit, "丸める単位", strict=True, minimum=0)
    after = _round_to(before * (1 - disc), mode, unit_dec)
    text = f"{_yen(before)} から {_yen(before - after)} 引いて {_yen(after)}"
    return {"割引前": before, "割引率": disc, "割引額": before - after, "割引後": after, "表示": text}


# {"責務":{"margin_info":"原価と売価から利益と利益率を求める"},
#  "処理":["原価（0 以上）と売価（0 より大きい）を検査する","利益 = 売価 - 原価、利益率 = 利益 ÷ 売価 を求める","利益率を百分率の表示文字列にする"],
#  "引数":{"cost":"原価","price":"売価"},
#  "戻り値":{"原価":"原価","売価":"売価","利益":"売価 - 原価","利益率":"利益 ÷ 売価（小数）","表示":"百分率の文字列（小数第一位）"},
#  "エラー":{"ValueError":"原価が負、売価が 0 以下の場合"}}
def margin_info(cost, price):
    unit_cost = _dec_check(cost, "原価", minimum=0)
    sale = _dec_check(price, "売価", strict=True, minimum=0)
    profit = sale - unit_cost
    rate = profit / sale
    # 表示は百分率の小数第一位まで
    pct = (rate * 100).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    return {"原価": unit_cost, "売価": sale, "利益": profit, "利益率": rate, "表示": f"{pct}%"}


# {"責務":{"price_for_margin":"原価と目標の利益率から売価を求める"},
#  "処理":["原価と利益率（0 以上 1 未満）を検査する","原価 ÷ (1 - 利益率) を端数の扱いと単位で丸める"],
#  "引数":{"cost":"原価（0 以上）","margin":"目標の利益率（小数。0 以上 1 未満）","mode":"端数の扱い","unit":"丸める単位（円）"},
#  "戻り値":"売価（Decimal）",
#  "エラー":{"ValueError":"原価が負、利益率が 0 以上 1 未満の外、端数の扱いや単位が不正な場合"}}
def price_for_margin(cost, margin, mode="四捨五入", unit=1):
    unit_cost = _dec_check(cost, "原価", minimum=0)
    target = _dec_check(margin, "利益率", minimum=0)
    if target >= 1:
        raise ValueError("利益率は 1 未満にしてください")
    unit_dec = _dec_check(unit, "丸める単位", strict=True, minimum=0)
    return _round_to(unit_cost / (1 - target), mode, unit_dec)


# {"責務":{"household_balance":"収入と支出の項目ごとの額から、合計と収支を求める"},
#  "処理":["項目名と額を検査する","収入と支出のそれぞれの合計を求める","収支 = 収入合計 - 支出合計 を求める"],
#  "引数":{"income":"収入の項目名と額の dict","expense":"支出の項目名と額の dict"},
#  "戻り値":{"収入合計":"収入の合計","支出合計":"支出の合計","収支":"収入合計 - 支出合計","内訳":"収入と支出の項目ごとの額","表示":"説明の文字列"},
#  "エラー":{"ValueError":"項目名が空、額が負、または数でない場合"}}
def household_balance(income, expense):
    income_sum = Decimal(0)
    expense_sum = Decimal(0)
    # 収入の項目を一つずつ検査して足す
    for name, amount in income.items():
        _check_item_name(name)
        income_sum += _dec_check(amount, f"収入「{name}」", minimum=0)
    # 支出の項目も同じ検査をして足す
    for name, amount in expense.items():
        _check_item_name(name)
        expense_sum += _dec_check(amount, f"支出「{name}」", minimum=0)
    balance = income_sum - expense_sum
    text = f"収入 {_yen(income_sum)} - 支出 {_yen(expense_sum)} = 収支 {_yen(balance)}"
    return {
        "収入合計": income_sum,
        "支出合計": expense_sum,
        "収支": balance,
        "内訳": {"収入": dict(income), "支出": dict(expense)},
        "表示": text,
    }


# {"責務":{"_check_item_name":"項目名が空でない文字列かを検査する"},
#  "処理":["文字列でなければ拒否する","前後の空白を除いて空なら拒否する"],
#  "引数":{"name":"項目名"},
#  "戻り値":"なし",
#  "エラー":{"ValueError":"項目名が文字列でない、または空の場合"}}
def _check_item_name(name):
    if not isinstance(name, str) or not name.strip():
        raise ValueError("項目名は空でない文字列にしてください")


# {"責務":{"pension_total":"年金の月額と受取月数から受取総額を求める"},
#  "処理":["月額（0 以上）と月数（0 以上の整数）を検査する","月額 × 月数 を求める"],
#  "引数":{"monthly":"月額","months":"受取月数（整数）"},
#  "戻り値":{"月額":"月額","月数":"受取月数","総額":"月額 × 月数","表示":"説明の文字列"},
#  "エラー":{"ValueError":"月額が負、月数が 0 未満や整数でない場合"},
#  "補足":["税や社会保険料は含まない（必要なら social_insurance や income_tax を別に使う）"]}
def pension_total(monthly, months):
    amount = _dec_check(monthly, "月額", minimum=0)
    count = _to_int(months, "受取月数", 0)
    total = amount * count
    return {"月額": amount, "月数": count, "総額": total, "表示": f"{_yen(amount)} × {count} か月 = {_yen(total)}"}


# {"責務":{"social_insurance":"給与に対する各保険料を、呼び出し側の率で求める"},
#  "処理":["給与（0 以上）と各項目の率（0 から 1）を検査する","各項目の額を給与 × 率 として端数の扱いと単位で丸める","合計と差引額を求める"],
#  "引数":{"gross":"給与（0 以上）","items":"(項目名, 率) の列。率は呼び出し側が渡す","mode":"端数の扱い","unit":"丸める単位（円）"},
#  "戻り値":{"給与":"給与","内訳":"項目名と額の dict","合計":"各項目の合計","差引":"給与 - 合計","表示":"説明の文字列"},
#  "エラー":{"ValueError":"項目が (名前, 率) の形でない、率が 0 から 1 の外、端数の扱いや単位が不正な場合"},
#  "補足":["率の値はこの関数に固定しない（保険料率は年度や地域で変わるため）"]}
def social_insurance(gross, items, mode="四捨五入", unit=1):
    pay = _dec_check(gross, "給与", minimum=0)
    unit_dec = _dec_check(unit, "丸める単位", strict=True, minimum=0)
    breakdown = {}
    total = Decimal(0)
    # 項目ごとに率を検査し、額を求めて合計に足す
    for row in items:
        if not isinstance(row, (tuple, list)) or len(row) != 2:
            raise ValueError("項目は (項目名, 率) の形にしてください")
        name, rate = row
        _check_item_name(name)
        ratio = _dec_check(rate, f"率「{name}」", minimum=0, maximum=1)
        amount = _round_to(pay * ratio, mode, unit_dec)
        breakdown[name] = amount
        total += amount
    text = f"給与 {_yen(pay)} から {_yen(total)} を差し引いて {_yen(pay - total)}"
    return {"給与": pay, "内訳": breakdown, "合計": total, "差引": pay - total, "表示": text}


# {"責務":{"income_tax":"課税所得に速算表（税率と控除額の段）を当てはめて所得税を求める"},
#  "処理":["課税所得と速算表を検査する（上限は段ごとに大きく、最後の段だけ上限が None）","課税所得以下の最初の段を選ぶ","課税所得 × 税率 - 控除額 を求め、0 未満は 0 にして端数の扱いで丸める"],
#  "引数":{"taxable":"課税所得（0 以上）","brackets":"(上限, 税率, 控除額) の列。最後の段の上限は None","mode":"端数の扱い","unit":"丸める単位（円）"},
#  "戻り値":{"課税所得":"課税所得","税率":"選んだ段の税率","控除額":"選んだ段の控除額","所得税":"丸めた税額","表示":"説明の文字列"},
#  "エラー":{"ValueError":"表が空、段の形が不正、上限の順序が不正、率や控除額が範囲外の場合"},
#  "補足":["税率の表は呼び出し側が渡す（税制の改正に合わせて表を差し替える）"]}
def income_tax(taxable, brackets, mode="切り捨て", unit=1):
    income = _dec_check(taxable, "課税所得", minimum=0)
    unit_dec = _dec_check(unit, "丸める単位", strict=True, minimum=0)
    rows = list(brackets)
    if not rows:
        raise ValueError("税率の表が空です")
    checked = []
    prev = None
    # 表の各段を検査する
    for i, row in enumerate(rows):
        if not isinstance(row, (tuple, list)) or len(row) != 3:
            raise ValueError("税率の表は (上限, 税率, 控除額) の形にしてください")
        upper, rate, deduction = row
        is_last = i == len(rows) - 1
        if upper is None:
            # None は最後の段だけに許す
            if not is_last:
                raise ValueError("上限が None なのは最後の段だけです")
        else:
            upper = _dec_check(upper, "段の上限", minimum=0)
            # 上限は段ごとに大きくなければならない
            if prev is not None and upper <= prev:
                raise ValueError("段の上限は順に大きくしてください")
            prev = upper
        if is_last and upper is not None:
            raise ValueError("最後の段の上限は None にしてください")
        ratio = _dec_check(rate, "段の税率", minimum=0, maximum=1)
        cut = _dec_check(deduction, "段の控除額", minimum=0)
        checked.append((upper, ratio, cut))
    # 課税所得以下の最初の段を選ぶ（最後の段は上限が None なので必ず当たる）
    chosen = checked[-1]
    for upper, ratio, cut in checked:
        if upper is None or income <= upper:
            chosen = (upper, ratio, cut)
            break
    _, ratio, cut = chosen
    raw = income * ratio - cut
    # 税額が負になる場合は 0 にする
    if raw < 0:
        raw = Decimal(0)
    tax = _round_to(raw, mode, unit_dec)
    text = f"課税所得 {_yen(income)} × {ratio} - 控除額 {_yen(cut)} = {_yen(tax)}"
    return {"課税所得": income, "税率": ratio, "控除額": cut, "所得税": tax, "表示": text}


# {"責務":{"convert_currency":"金額を換算率で別の通貨の額に換える"},
#  "処理":["金額（0 以上）・換算率（0 より大きい）・小数の桁数（0 以上の整数）を検査する","金額 × 換算率 を、桁数に合わせた単位で丸める"],
#  "引数":{"amount":"元の通貨の金額","rate":"元の通貨 1 単位あたりの換算後の額（呼び出し側が渡す）","digits":"換算後の小数の桁数（0 以上）","mode":"端数の扱い"},
#  "戻り値":{"元の金額":"元の金額","換算率":"換算率","換算後":"換算後の額","表示":"説明の文字列"},
#  "エラー":{"ValueError":"金額が負、換算率が 0 以下、桁数が 0 未満や整数でない、端数の扱いが不正な場合"},
#  "補足":["換算率は呼び出し側が引数で渡す。この関数は外部の為替情報を取りに行かない"]}
def convert_currency(amount, rate, digits=0, mode="四捨五入"):
    value = _dec_check(amount, "金額", minimum=0)
    factor = _dec_check(rate, "換算率", strict=True, minimum=0)
    places = _to_int(digits, "小数の桁数", 0)
    # 桁数に合わせた丸めの単位（桁数 2 なら 0.01）
    unit_dec = Decimal(1).scaleb(-places)
    converted = _round_to(value * factor, mode, unit_dec)
    text = f"{format(value, ',f')} × {factor} = {format(converted, ',f')}"
    return {"元の金額": value, "換算率": factor, "換算後": converted, "表示": text}


# {"責務":{"significant_figures":"数を指定の有効数字の桁数に丸めて、桁を揃えた文字列にする"},
#  "処理":["値と桁数（1 以上の整数）を検査する","最上位の桁から指定の桁数になる位で四捨五入する","丸めで桁が一つ増えた場合は、その位に揃え直す","通常の（指数でない）表記の文字列にする"],
#  "引数":{"value":"有効数字に整える数","digits":"有効数字の桁数（1 以上）"},
#  "戻り値":"有効数字の桁数に揃えた文字列（例: 3.14159 を 3 桁で 3.14、9.996 を 3 桁で 10.0）",
#  "エラー":{"ValueError":"値が数でない、桁数が 1 未満や整数でない、桁数が大きすぎて計算できない場合"}}
def significant_figures(value, digits):
    number = _to_dec(value, "値")
    count = _to_int(digits, "有効数字の桁数", 1)
    # 最上位の桁の位置（例: 1234 なら 3、0.0012 なら -3）
    top = number.adjusted()
    exp = top - count + 1
    try:
        rounded = number.quantize(Decimal(1).scaleb(exp), rounding=ROUND_HALF_UP)
        # 丸めで最上位が一つ増えた場合（9.996 → 10.00）は、一桁上の位で揃え直す
        if rounded != 0 and rounded.adjusted() > top:
            rounded = number.quantize(Decimal(1).scaleb(exp + 1), rounding=ROUND_HALF_UP)
    except InvalidOperation:
        raise ValueError("桁数が大きすぎて計算できません") from None
    return format(rounded, "f")


# {"責務":{"convert_unit":"分量を、単位ごとの基準の係数の表で別の単位に換える"},
#  "処理":["単位の名前が表にあるかと、係数が正かを検査する","値 × 元の単位の係数 ÷ 先の単位の係数 を求める"],
#  "引数":{"value":"元の分量","from_unit":"元の単位の名前","to_unit":"先の単位の名前","table":"単位の名前 → 基準単位での係数（正の数）の dict"},
#  "戻り値":"換算後の分量（Decimal）",
#  "エラー":{"ValueError":"単位が表にない、係数が 0 以下、値が数でない場合"},
#  "補足":["表は利用者が用意する（この関数に単位の表を固定しない）"]}
def convert_unit(value, from_unit, to_unit, table):
    amount = _to_dec(value, "分量")
    if from_unit not in table or to_unit not in table:
        raise ValueError("単位が表にありません")
    base_from = _dec_check(table[from_unit], f"単位「{from_unit}」の係数", strict=True, minimum=0)
    base_to = _dec_check(table[to_unit], f"単位「{to_unit}」の係数", strict=True, minimum=0)
    return amount * base_from / base_to


# {"責務":{"road_value":"路線価・面積・補正率から評価額を求める"},
#  "処理":["路線価（0 以上）・面積（0 より大きい）・補正率（0 以上）を検査する","路線価 × 面積 × 補正率 を端数の扱いと単位で丸める"],
#  "引数":{"price_per_m2":"路線価（1 平方メートルあたり。単位は呼び出し側が決める）","area_m2":"面積（平方メートル）","adjust_rate":"補正率（小数。呼び出し側が渡す）","mode":"端数の扱い","unit":"丸める単位"},
#  "戻り値":{"路線価":"路線価","面積":"面積","補正率":"補正率","評価額":"丸めた評価額","表示":"説明の文字列"},
#  "エラー":{"ValueError":"路線価が負、面積が 0 以下、補正率が負、端数の扱いや単位が不正な場合"},
#  "補足":["補正の種類と率は表として呼び出し側が渡す（この関数は補正の表を持たない）"]}
def road_value(price_per_m2, area_m2, adjust_rate=1, mode="切り捨て", unit=1):
    price = _dec_check(price_per_m2, "路線価", minimum=0)
    area = _dec_check(area_m2, "面積", strict=True, minimum=0)
    ratio = _dec_check(adjust_rate, "補正率", minimum=0)
    unit_dec = _dec_check(unit, "丸める単位", strict=True, minimum=0)
    value = _round_to(price * area * ratio, mode, unit_dec)
    text = f"路線価 {_yen(price)} × 面積 {area} m² × 補正率 {ratio} = {_yen(value)}"
    return {"路線価": price, "面積": area, "補正率": ratio, "評価額": value, "表示": text}


# {"責務":{"volume_m3":"角材の幅・厚さ・長さ（mm）と本数から材積（立方メートル）を求める"},
#  "処理":["各寸法と本数（0 より大きい）を検査する","幅 × 厚さ × 長さ × 本数 を 10 の 9 乗で割って立方メートルにする"],
#  "引数":{"width_mm":"幅（mm）","thickness_mm":"厚さ（mm）","length_mm":"長さ（mm）","count":"本数（既定は 1）"},
#  "戻り値":{"材積m3":"材積（立方メートル。Decimal）","表示":"説明の文字列"},
#  "エラー":{"ValueError":"寸法や本数が 0 以下、または数でない場合"}}
def volume_m3(width_mm, thickness_mm, length_mm, count=1):
    width = _dec_check(width_mm, "幅", strict=True, minimum=0)
    thickness = _dec_check(thickness_mm, "厚さ", strict=True, minimum=0)
    length = _dec_check(length_mm, "長さ", strict=True, minimum=0)
    pieces = _dec_check(count, "本数", strict=True, minimum=0)
    # 1 立方メートルは 10 の 9 乗立方ミリメートル
    volume = width * thickness * length * pieces / Decimal(10) ** 9
    return {"材積m3": volume, "表示": f"{format(volume, 'f')} m3"}


# {"責務":{"sum_donations":"寄付の（名前, 額）の列を、件数・合計・人別の額にまとめる"},
#  "処理":["各行の形と名前・額を検査する","件数と合計を数える","名前ごとの合計を dict にまとめる"],
#  "引数":{"records":"(名前, 額) の列"},
#  "戻り値":{"件数":"行の数","合計":"全体の合計","人別":"名前 → 合計の dict","表示":"説明の文字列"},
#  "エラー":{"ValueError":"行が (名前, 額) の形でない、名前が空、額が負の場合"}}
def sum_donations(records):
    count = 0
    total = Decimal(0)
    by_name = {}
    # 寄付の行を一つずつ検査して集計する
    for row in records:
        if not isinstance(row, (tuple, list)) or len(row) != 2:
            raise ValueError("寄付は (名前, 額) の形にしてください")
        name, amount = row
        _check_item_name(name)
        value = _dec_check(amount, f"寄付「{name}」の額", minimum=0)
        count += 1
        total += value
        by_name[name] = by_name.get(name, Decimal(0)) + value
    return {"件数": count, "合計": total, "人別": by_name, "表示": f"{count} 件・合計 {_yen(total)}"}


# {"責務":{"assign_duty":"当番の名前を、回数が均等になるように順番に並べる"},
#  "処理":["名前（空でない・重複なし）と回数（1 以上）を検査する","乱数の種を固定した乱数で、名前の順を一巡ごとに混ぜる","回数の分だけ並べ、最後の一巡は途中で止める"],
#  "引数":{"names":"当番になる人の名前の列","slots":"当番の回数（一回が一つの枠）","seed":"乱数の種（整数。同じ種なら同じ結果）"},
#  "戻り値":{"順番":"当番の名前の列（slots 個）","回数":"名前 → 当番の回数の dict"},
#  "エラー":{"ValueError":"名前が空・重複・空の列の場合、回数が 1 未満、種が整数でない場合"},
#  "補足":["どの名前の回数も、最大と最小の差が 1 以内になる"]}
def assign_duty(names, slots, seed):
    people = list(names)
    if not people:
        raise ValueError("名前の列が空です")
    for name in people:
        _check_item_name(name)
    if len(set(people)) != len(people):
        raise ValueError("名前が重複しています")
    count = _to_int(slots, "当番の回数", 1)
    # 種を固定した乱数で、同じ種なら同じ順番になる
    rng = random.Random(_to_int(seed, "乱数の種", -(2 ** 63)))
    order = []
    # 一巡ごとに名前の順を混ぜて、枠が埋まるまで並べる
    while len(order) < count:
        round_names = list(people)
        rng.shuffle(round_names)
        order.extend(round_names)
    order = order[:count]
    tally = {name: 0 for name in people}
    for name in order:
        tally[name] += 1
    return {"順番": order, "回数": tally}
