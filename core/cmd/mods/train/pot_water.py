# 鍋の水の量を求める（U4520）。鍋の直径と深さ（cm）と材料の量（L）から、水の量（L）を求める。
# 鍋を円柱とみなして容量を求め、材料の量を引く。外部接続をせず、標準ライブラリだけを使う。
# {"責務":{"module":"鍋の水の量（L）の計算を行う"},
#  "処理":["_check_number: 数値の型・有限性・符号を検査する","pot_water_liters: 円柱の容量を求め、材料の量を引く。材料が容量を超える時は拒否する"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}


# {"責務":{"_check_number":"渡された値が有効な実数かを検査し、float にして返す"},
#  "処理":["bool は数として扱わない","int と float 以外は拒否する","inf と nan は拒否する","positive が True なら 0 より大きいことを要求する","positive が False なら負の値を拒否する"],
#  "引数":{"value":"検査する値","name":"エラー文に出す項目名","positive":"True なら 0 より大きいことを要求する"},
#  "戻り値":"検査済みの float",
#  "副作用":{},
#  "エラー":{"ValueError":"数でない・bool・有限でない・符号の条件に合わない場合"}}
def _check_number(value, name, positive=False):
    # bool は int の一種だが、量や寸法として意味がないので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数で指定してください")
    # inf と nan は計算結果を壊すので拒否する
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(f"{name} は有限の数で指定してください")
    # 直径と深さは 0 より大きいことが必要
    if positive:
        if value <= 0:
            raise ValueError(f"{name} は 0 より大きい数で指定してください")
    # 材料の量は負の値だけを拒否する（0 は材料なしとして許す）
    elif value < 0:
        raise ValueError(f"{name} は 0 以上の数で指定してください")
    return float(value)


# {"責務":{"pot_water_liters":"鍋の直径と深さ（cm）から円柱の容量（L）を求め、材料の量（L）を引いた水の量（L）を求める"},
#  "処理":["直径と深さを 0 より大きい有限の数として検査する","材料の量を 0 以上の有限の数として検査する","円柱の容量（cm3）を求めて L に直す","材料の量が容量を超えるなら拒否し、超えなければ容量から材料の量を引く"],
#  "引数":{"diameter_cm":"鍋の直径（cm）。0 より大きい","depth_cm":"鍋の深さ（cm）。0 より大きい","material_l":"材料の量（L）。0 以上"},
#  "戻り値":"水の量（L）の float",
#  "副作用":{},
#  "エラー":{"ValueError":"直径・深さが 0 以下、材料の量が負、材料の量が容量を超える、数でない、または有限でない場合"}}
def pot_water_liters(diameter_cm, depth_cm, material_l):
    # 直径・深さ・材料の量を検査する
    diameter = _check_number(diameter_cm, "直径", positive=True)
    depth = _check_number(depth_cm, "深さ", positive=True)
    material = _check_number(material_l, "材料の量", positive=False)
    # 円柱の容量を求める（半径の二乗 × 円周率 × 深さ、cm3 を L に直すため 1,000 で割る）
    capacity = 3.141592653589793 * (diameter / 2) ** 2 * depth / 1000
    # 材料が鍋の容量を超える時は、水の量を推測で補わず拒否する
    if material > capacity:
        raise ValueError("材料の量が鍋の容量を超えています")
    return capacity - material
