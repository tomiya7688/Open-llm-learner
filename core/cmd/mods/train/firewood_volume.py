# 薪の体積を求める（U4516）。薪の長さ・幅・高さ（cm）と本数から、体積（立方メートル）を求める。
# 外部接続をせず、入力と出力だけで動く。標準ライブラリだけを使う。
# {"責務":{"module":"薪の体積（m3）の計算を行う"},
#  "処理":["_check_number: 数値の型・有限性・符号を検査する","firewood_m3: 三辺と本数を検査し、cm を m に直して掛ける"],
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
    # 寸法は 0 より大きいことが必要。0 や負の値は推測で補わず拒否する
    if positive and value <= 0:
        raise ValueError(f"{name} は 0 より大きい数で指定してください")
    return float(value)


# {"責務":{"firewood_m3":"薪の長さ・幅・高さ（cm）と本数から体積（m3）を求める"},
#  "処理":["長さ・幅・高さを 0 より大きい有限の数として検査する","本数を 1 以上の整数として検査する","三辺の積に本数を掛け、cm3 を m3 に直すため 1,000,000 で割る"],
#  "引数":{"length_cm":"薪の長さ（cm）。0 より大きい","width_cm":"薪の幅（cm）。0 より大きい","height_cm":"薪の高さ（cm）。0 より大きい","count":"薪の本数。1 以上の整数"},
#  "戻り値":"体積（m3）の float",
#  "副作用":{},
#  "エラー":{"ValueError":"寸法が 0 以下・数でない・有限でない、または本数が 1 以上の整数でない場合"}}
def firewood_m3(length_cm, width_cm, height_cm, count):
    # 寸法を検査する
    length = _check_number(length_cm, "長さ", positive=True)
    width = _check_number(width_cm, "幅", positive=True)
    height = _check_number(height_cm, "高さ", positive=True)
    # 本数は整数のみ受け付ける（bool は整数扱いしない）
    if isinstance(count, bool) or not isinstance(count, int) or count < 1:
        raise ValueError("本数は 1 以上の整数で指定してください")
    # cm3 を m3 に直す（1 m = 100 cm なので 100 の三乗 = 1,000,000）
    return length * width * height * count / 1_000_000
