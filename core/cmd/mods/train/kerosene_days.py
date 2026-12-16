# 灯油の残りの日数を求める（U4517）。残りの量（L）と一日の使用量（L）から、使える日数を切り捨てて求める。
# 外部接続をせず、入力と出力だけで動く。標準ライブラリだけを使う。
# {"責務":{"module":"灯油の残りの日数の計算を行う"},
#  "処理":["_check_number: 数値の型・有限性・符号を検査する","kerosene_days_left: 残量と使用量を検査し、残量を使用量で割って切り捨てる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}


# {"責務":{"_check_number":"渡された値が有効な実数かを検査し、float にして返す"},
#  "処理":["bool は数として扱わない","int と float 以外は拒否する","inf と nan は拒否する","positive が True なら 0 より大きいことを要求する","positive が False なら負の値を拒否する"],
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
    # 使用量は 0 で割れないので 0 より大きいことを要求する
    if positive:
        if value <= 0:
            raise ValueError(f"{name} は 0 より大きい数で指定してください")
    # 残りの量は負の値だけを拒否する（0 は残りなしとして許す）
    elif value < 0:
        raise ValueError(f"{name} は 0 以上の数で指定してください")
    return float(value)


# {"責務":{"kerosene_days_left":"残りの量（L）を一日の使用量（L）で割り、使える日数を切り捨てて求める"},
#  "処理":["残りの量を 0 以上の有限の数として検査する","一日の使用量を 0 より大きい有限の数として検査する","残りの量を使用量で割り、小数を切り捨てて整数にする"],
#  "引数":{"remaining_l":"残りの灯油の量（L）。0 以上","daily_l":"一日の使用量（L）。0 より大きい"},
#  "戻り値":"使える日数（整数）",
#  "副作用":{},
#  "エラー":{"ValueError":"残りの量が負・使用量が 0 以下・数でない・有限でない場合"}}
def kerosene_days_left(remaining_l, daily_l):
    # 残りの量を検査する（0 は残りなしとして許す）
    remaining = _check_number(remaining_l, "残りの量", positive=False)
    # 一日の使用量は 0 で割れないので 0 より大きいことを要求する
    daily = _check_number(daily_l, "一日の使用量", positive=True)
    # 残りの量を使用量で割り、切り捨てて日数にする
    return int(remaining // daily)
