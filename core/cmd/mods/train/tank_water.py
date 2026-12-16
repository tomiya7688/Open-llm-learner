# 水槽の水の量を求める（U4519）。縦・横・深さ（cm）から、水の量（リットル）を求める。
# 外部接続をせず、入力と出力だけで動く。標準ライブラリだけを使う。
# {"責務":{"module":"水槽の水の量（L）の計算を行う"},
#  "処理":["_check_number: 数値の型・有限性・符号を検査する","tank_water_liters: 三辺を検査し、縦と横と深さの積を 1,000 で割る"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}


# {"責務":{"_check_number":"渡された値が有効な実数かを検査し、float にして返す"},
#  "処理":["bool は数として扱わない","int と float 以外は拒否する","inf と nan は拒否する","positive が True なら 0 より大きいことを要求する"],
#  "引数":{"value":"検査する値","name":"エラー文に出す項目名","positive":"True なら 0 より大きいことを要求する"},
#  "戻り値":"検査済みの float",
#  "副作用":{},
#  "エラー":{"ValueError":"数でない・bool・有限でない・符号の条件に合わない場合"}}
def _check_number(value, name, positive=False):
    # bool は int の一種だが、寸法として意味がないので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数で指定してください")
    # inf と nan は計算結果を壊すので拒否する
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(f"{name} は有限の数で指定してください")
    # 水槽の寸法は 0 より大きいことが必要
    if positive and value <= 0:
        raise ValueError(f"{name} は 0 より大きい数で指定してください")
    return float(value)


# {"責務":{"tank_water_liters":"縦・横・深さ（cm）から水の量（L）を求める"},
#  "処理":["縦・横・深さを 0 より大きい有限の数として検査する","縦と横と深さの積（cm3）を 1,000 で割り、リットルに直す"],
#  "引数":{"length_cm":"縦（cm）。0 より大きい","width_cm":"横（cm）。0 より大きい","depth_cm":"深さ（cm）。0 より大きい"},
#  "戻り値":"水の量（L）の float",
#  "副作用":{},
#  "エラー":{"ValueError":"寸法が 0 以下・数でない・有限でない場合"}}
def tank_water_liters(length_cm, width_cm, depth_cm):
    # 三辺を検査する
    length = _check_number(length_cm, "縦", positive=True)
    width = _check_number(width_cm, "横", positive=True)
    depth = _check_number(depth_cm, "深さ", positive=True)
    # cm3 を L に直す（1 L = 1,000 cm3）
    return length * width * depth / 1000
