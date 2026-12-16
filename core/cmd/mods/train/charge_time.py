# 充電の時間の目安を求める（U4518）。電池の容量（Wh）と充電器の出力（W）と効率（割合）から、かかる時間（時間）を求める。
# 効率は 0 より大きく 1 以下の割合で受け取る（例: 0.8）。外部接続をせず、標準ライブラリだけを使う。
# {"責務":{"module":"充電の時間の目安（時間）の計算を行う"},
#  "処理":["_check_number: 数値の型・有限性・符号を検査する","charge_hours: 容量・出力・効率を検査し、容量を出力と効率の積で割って小数第一位に丸める"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}


# {"責務":{"_check_number":"渡された値が有効な実数かを検査し、float にして返す"},
#  "処理":["bool は数として扱わない","int と float 以外は拒否する","inf と nan は拒否する","positive が True なら 0 より大きいことを要求する"],
#  "引数":{"value":"検査する値","name":"エラー文に出す項目名","positive":"True なら 0 より大きいことを要求する"},
#  "戻り値":"検査済みの float",
#  "副作用":{},
#  "エラー":{"ValueError":"数でない・bool・有限でない・符号の条件に合わない場合"}}
def _check_number(value, name, positive=False):
    # bool は int の一種だが、量として意味がないので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数で指定してください")
    # inf と nan は計算結果を壊すので拒否する
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(f"{name} は有限の数で指定してください")
    # 容量・出力・効率は 0 で割れないよう、0 より大きいことを要求する
    if positive and value <= 0:
        raise ValueError(f"{name} は 0 より大きい数で指定してください")
    return float(value)


# {"責務":{"charge_hours":"電池の容量（Wh）を充電器の出力（W）と効率で割り、充電の時間（時間）を求める"},
#  "処理":["容量と出力を 0 より大きい有限の数として検査する","効率を 0 より大きく 1 以下の数として検査する","容量を出力と効率の積で割り、小数第一位に丸める"],
#  "引数":{"capacity_wh":"電池の容量（Wh）。0 より大きい","output_w":"充電器の出力（W）。0 より大きい","efficiency":"効率（割合）。0 より大きく 1 以下（例: 0.8）"},
#  "戻り値":"充電の時間（時間）の float。小数第一位まで",
#  "副作用":{},
#  "エラー":{"ValueError":"容量・出力が 0 以下、効率が 0 より大きく 1 以下でない、数でない、または有限でない場合"}}
def charge_hours(capacity_wh, output_w, efficiency):
    # 容量と出力を検査する
    capacity = _check_number(capacity_wh, "容量", positive=True)
    output = _check_number(output_w, "出力", positive=True)
    # 効率は割合なので、0 より大きく 1 以下であることを要求する（百分率と推測しない）
    eff = _check_number(efficiency, "効率", positive=True)
    if eff > 1:
        raise ValueError("効率は 0 より大きく 1 以下の割合で指定してください")
    # 容量を実効の出力で割り、時間を求めて小数第一位に丸める
    return round(capacity / (output * eff), 1)
