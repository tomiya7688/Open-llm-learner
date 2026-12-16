# 排水にかかる時間（U4811）。水量と排水の流量から、排水にかかる分数（切り上げ）を求める。
# 外部への通信・ファイルの読み書き・GPU は使わない。
# 判断: 水量は 0 以上、流量は 0 より大きい値だけを受け付ける（設計書に無い値の扱いを仮に決めた）。
#       割り算は文字列経由の Decimal で行い、浮動小数の誤差で分数が一つ増えないようにする。
import math
from decimal import Decimal, ROUND_CEILING


# {"責務":{"_to_decimal":"数値を検査し、誤差の少ない Decimal に変換する"},
#  "処理":["bool・文字列・None を拒否する","nan と inf を拒否する","str() を経由して Decimal にする"],
#  "引数":{"value":"検査する値","name":"エラー文に使う項目名"},
#  "戻り値":{"Decimal":"検査済みの値"},
#  "エラー":"数値でない、または有限でない時は ValueError"}
def _to_decimal(value, name):
    # bool は int の一種だが、数値の指定としては拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name} は有限の数で指定してください")
    return Decimal(str(value))


# {"責務":{"drain_time_minutes":"水量と流量から排水にかかる分数を切り上げで求める"},
#  "処理":["水量と流量を検査する","水量が 0 なら 0 を返す","水量を流量で割り、切り上げる"],
#  "引数":{"volume_l":"水量（リットル、0 以上）","flow_l_per_min":"流量（リットル毎分、0 より大きい）"},
#  "戻り値":{"int":"排水にかかる分数（切り上げ）"},
#  "副作用":"なし",
#  "エラー":"水量が負、流量が 0 以下、または数値でない時は ValueError"}
def drain_time_minutes(volume_l, flow_l_per_min):
    volume = _to_decimal(volume_l, "水量")
    flow = _to_decimal(flow_l_per_min, "流量")
    if volume < 0:
        raise ValueError("水量は 0 以上で指定してください")
    if flow <= 0:
        raise ValueError("流量は 0 より大きい値で指定してください")
    # 水量が 0 なら割り算をせずに 0 分とする
    if volume == 0:
        return 0
    minutes = (volume / flow).to_integral_value(rounding=ROUND_CEILING)
    return int(minutes)
