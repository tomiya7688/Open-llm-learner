#!/usr/bin/env python3
# 布の縮みを見込んだ寸法の増し分（センチメートル）を求める純粋な計算。外部接続・ファイル入出力・GPU は使わない。
# 設計書に具体値が無いため、次の値を仮に決めた（後で設計書へ反映する）。
#   - 布の種類と一回の洗いあたりの縮み率: cotton（綿）0.03、linen（麻）0.025、wool（毛）0.015、polyester（ポリエステル）0.01
#   - 寸法: 1 cm 以上 1000 cm 以下
#   - 洗う回数: 0 回以上 50 回以下の整数
#   - 増し分は寸法に縮み率と洗う回数を掛け、小数点以下一桁に四捨五入する（十進数で計算し、浮動小数点の誤差を避ける）
# {"責務":{"fabric_shrink_allowance":"布の種類と洗う回数から、寸法に見込む縮みの増し分（センチメートル）を求める"},
#  "処理":["入力を検査する","布の種類から縮み率を選ぶ","寸法に縮み率と洗う回数を掛け、小数点以下一桁に四捨五入する","表示用の文字列を作る"],
#  "引数":[],"戻り値":[],"副作用":{}}
from decimal import Decimal, ROUND_HALF_UP

# 布の種類ごとの一回の洗いあたりの縮み率
SHRINK_RATE_BY_FABRIC = {"cotton": 0.03, "linen": 0.025, "wool": 0.015, "polyester": 0.01}
# 寸法（センチメートル）の許容範囲
LENGTH_MIN_CM = 1
LENGTH_MAX_CM = 1000
# 洗う回数の許容範囲
WASH_MIN = 0
WASH_MAX = 50


# {"責務":{"_check_length":"寸法が許容範囲の数値であることを検査する"},"処理":["bool を除外して数値か確かめる","範囲内か確かめる"],"引数":{"length_cm":"寸法（センチメートル）"},"戻り値":{"なし":"検査に通れば何も返さない"},"副作用":{},"エラー":{"ValueError":"数値でない、または範囲外の時"},"補足":["真偽値は数値として扱わない"]}
def _check_length(length_cm):
    # 真偽値は int の部分型なので、先に除外する
    if isinstance(length_cm, bool) or not isinstance(length_cm, (int, float)):
        raise ValueError("length_cm は数値で指定してください")
    if not (LENGTH_MIN_CM <= length_cm <= LENGTH_MAX_CM):
        raise ValueError("length_cm は 1 以上 1000 以下で指定してください")


# {"責務":{"_check_wash_count":"洗う回数が許容範囲の整数であることを検査する"},"処理":["bool を除外して int か確かめる","範囲内か確かめる"],"引数":{"wash_count":"洗う回数"},"戻り値":{"なし":"検査に通れば何も返さない"},"副作用":{},"エラー":{"ValueError":"整数でない、または範囲外の時"},"補足":["真偽値は整数として扱わない"]}
def _check_wash_count(wash_count):
    # 真偽値は int の部分型なので、先に除外する
    if isinstance(wash_count, bool) or not isinstance(wash_count, int):
        raise ValueError("wash_count は整数で指定してください")
    if not (WASH_MIN <= wash_count <= WASH_MAX):
        raise ValueError("wash_count は 0 以上 50 以下で指定してください")


# {"責務":{"fabric_shrink_allowance":"布の種類と洗う回数から、寸法に見込む縮みの増し分（センチメートル）を求める"},"処理":["布の種類を検査する","寸法と洗う回数を検査する","寸法に縮み率と洗う回数を掛け、小数点以下一桁に四捨五入する","表示用の文字列を作る"],"引数":{"fabric_type":"布の種類（cotton・linen・wool・polyester のいずれか）","length_cm":"寸法（センチメートル、1 以上 1000 以下）","wash_count":"洗う回数（0 以上 50 以下の整数）"},"戻り値":{"allowance_cm":"増し分（センチメートル、小数点以下一桁の数値）","display":"表示用の文字列"},"副作用":{},"エラー":{"ValueError":"布の種類が未知、または寸法・洗う回数が範囲外・不正な型の時"},"補足":["四捨五入は ROUND_HALF_UP を使う","増し分は寸法と洗う回数に比例する"]}
def fabric_shrink_allowance(fabric_type, length_cm, wash_count):
    # 未知の布の種類は縮み率を決められないので拒否する
    if fabric_type not in SHRINK_RATE_BY_FABRIC:
        raise ValueError("fabric_type は cotton・linen・wool・polyester のいずれかで指定してください")
    _check_length(length_cm)
    _check_wash_count(wash_count)
    # 十進数に直してから掛け、四捨五入で小数点以下一桁にする
    rate = Decimal(str(SHRINK_RATE_BY_FABRIC[fabric_type]))
    raw = Decimal(str(length_cm)) * rate * wash_count
    allowance = raw.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    # 表示用の文字列を作る
    display = f"増し分 {allowance} センチメートル（{fabric_type}・{wash_count} 回洗う）"
    return {"allowance_cm": float(allowance), "display": display}
