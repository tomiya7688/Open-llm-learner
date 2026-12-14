# 農機の燃料の量と作業時間の換算（U2404）。面積と作業能率から作業時間を求め、出力と燃料消費率から燃料の量を求める。
# 燃料消費率と密度は呼び出し側が機器の表示値で渡し、モジュールには既定値を持たない。標準ライブラリだけを使う。
# {"責務":{"module":"作業時間と燃料の量（L）の換算を行う"},
#  "処理":["_check_number: 数値の型・有限性・符号を検査する","work_hours: 面積を能率で割って作業時間を求める","fuel_liters: 出力・時間・消費率から燃料の量を求める","fuel_for_area: 作業時間を求めてから燃料の量を求める"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}


# {"責務":{"_check_number":"渡された値が有効な実数かを検査し、float にして返す"},
#  "処理":["bool は数として扱わない","int と float 以外は拒否する","inf と nan は拒否する","負の値を許すかどうかに従って符号を検査する"],
#  "引数":{"value":"検査する値","name":"エラー文に出す項目名","positive":"True なら 0 より大きいことを要求する","allow_zero":"True なら 0 を許す（positive が False のときだけ使う）"},
#  "戻り値":"検査済みの float",
#  "副作用":{},
#  "エラー":{"ValueError":"数でない・bool・有限でない・負の値・能率や密度の 0 以下の場合"}}
def _check_number(value, name, positive=False):
    # bool は int の一種だが、面積や能率として意味がないので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数で指定してください")
    # inf と nan は計算結果を壊すので拒否する
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(f"{name} は有限の数で指定してください")
    # 能率や密度は 0 より大きいことが必要
    if positive:
        if value <= 0:
            raise ValueError(f"{name} は 0 より大きい数で指定してください")
    # それ以外の量は負の値だけを拒否する（0 は許す）
    elif value < 0:
        raise ValueError(f"{name} は 0 以上の数で指定してください")
    return float(value)


# {"責務":{"work_hours":"面積と作業能率から作業時間（時間）を求める"},
#  "処理":["面積を 0 以上の有限の数として検査する","能率を 0 より大きい有限の数として検査する","面積を能率で割って作業時間を求める"],
#  "引数":{"area_ha":"作業面積（ha）。0 以上","rate_ha_per_h":"作業能率（ha/時）。0 より大きい"},
#  "戻り値":"作業時間（時間）の float",
#  "副作用":{},
#  "エラー":{"ValueError":"面積が負・能率が 0 以下・数でない・有限でない場合"}}
def work_hours(area_ha, rate_ha_per_h):
    # 面積を検査する（0 は作業なしとして許す）
    area = _check_number(area_ha, "面積", positive=False)
    # 能率は 0 だと時間が定まらないので、0 より大きいことを要求する
    rate = _check_number(rate_ha_per_h, "作業能率", positive=True)
    # 作業時間 = 面積 ÷ 能率
    return area / rate


# {"責務":{"fuel_liters":"出力・作業時間・燃料消費率・密度から燃料の量（L）を求める"},
#  "処理":["出力・時間・消費率を 0 以上の有限の数として検査する","密度を 0 より大きい有限の数として検査する","出力 × 時間 × 消費率 ÷ 1000 ÷ 密度 を計算する"],
#  "引数":{"power_kw":"機関の出力（kW）。0 以上","hours":"作業時間（時間）。0 以上","sfc_g_per_kwh":"燃料消費率（g/kWh）。機器の表示値を呼び出し側が渡す。0 以上","density_kg_per_l":"燃料の密度（kg/L）。機器の表示値を呼び出し側が渡す。0 より大きい"},
#  "戻り値":"燃料の量（L）の float",
#  "副作用":{},
#  "エラー":{"ValueError":"負の値・密度が 0 以下・数でない・有限でない場合"}}
def fuel_liters(power_kw, hours, sfc_g_per_kwh, density_kg_per_l):
    # 各量を検査する（0 は許し、負の値は拒否する）
    power = _check_number(power_kw, "出力", positive=False)
    time_h = _check_number(hours, "作業時間", positive=False)
    sfc = _check_number(sfc_g_per_kwh, "燃料消費率", positive=False)
    # 密度は割る数なので 0 を拒否する
    density = _check_number(density_kg_per_l, "密度", positive=True)
    # 出力 × 時間 × 消費率 でグラムの燃料量になる
    grams = power * time_h * sfc
    # 1000 で kg、密度で割って L にする
    return grams / 1000 / density


# {"責務":{"fuel_for_area":"面積・能率・出力・消費率・密度から、作業に必要な燃料の量（L）を求める"},
#  "処理":["work_hours で作業時間を求める","fuel_liters で作業時間に対する燃料の量を求める"],
#  "引数":{"area_ha":"作業面積（ha）。0 以上","rate_ha_per_h":"作業能率（ha/時）。0 より大きい","power_kw":"機関の出力（kW）。0 以上","sfc_g_per_kwh":"燃料消費率（g/kWh）。呼び出し側が渡す","density_kg_per_l":"燃料の密度（kg/L）。呼び出し側が渡す。0 より大きい"},
#  "戻り値":"燃料の量（L）の float",
#  "副作用":{},
#  "エラー":{"ValueError":"work_hours と fuel_liters の条件に当たる場合"}}
def fuel_for_area(area_ha, rate_ha_per_h, power_kw, sfc_g_per_kwh, density_kg_per_l):
    # 先に作業時間を求める（不正な面積・能率はここで ValueError になる）
    hours = work_hours(area_ha, rate_ha_per_h)
    # 作業時間に対する燃料の量を求める
    return fuel_liters(power_kw, hours, sfc_g_per_kwh, density_kg_per_l)
