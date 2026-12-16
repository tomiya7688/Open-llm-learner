#!/usr/bin/env python3
# 半田付けのこて先の温度と、一か所あたりの時間を求める純粋な計算。外部接続・ファイル入出力・GPU は使わない。
# 設計書に具体値が無いため、次の値を仮に決めた（後で設計書へ反映する）。
#   - 部品の種類と温度: chip（チップ部品）320 度、lead（リード部品）350 度、large（大型部品・放熱の大きいもの）380 度
#   - 時間: 2 秒の基本時間に、基板の厚さ 1 mm あたり 1.5 秒を足し、切り上げで整数秒にする（余裕を持たせるため切り上げ）
#   - 基板の厚さ: 0.1 mm 以上 10.0 mm 以下
# {"責務":{"solder_joint_time":"部品の種類と基板の厚さから、こて先の温度（度）と一か所あたりの時間（秒）を求める"},
#  "処理":["入力を検査する","部品の種類から温度の段を選ぶ","厚さから時間を求め、切り上げで整数秒にする","表示用の文字列を作る"],
#  "引数":[],"戻り値":[],"副作用":{}}
import math

# 部品の種類ごとのこて先の温度（度）
TEMPERATURE_BY_PART = {"chip": 320, "lead": 350, "large": 380}
# 基本の時間（秒）と、厚さ 1 mm あたりに足す時間（秒）
BASE_SECONDS = 2.0
SECONDS_PER_MM = 1.5
# 基板の厚さの許容範囲（mm）
THICKNESS_MIN_MM = 0.1
THICKNESS_MAX_MM = 10.0


# {"責務":{"_check_thickness":"基板の厚さが許容範囲の数値であることを検査する"},"処理":["bool を除外して数値か確かめる","範囲内か確かめる"],"引数":{"thickness_mm":"基板の厚さ（mm）"},"戻り値":{"なし":"検査に通れば何も返さない"},"副作用":{},"エラー":{"ValueError":"数値でない、または範囲外の時"},"補足":["真偽値は数値として扱わない"]}
def _check_thickness(thickness_mm):
    # 真偽値は int の部分型なので、先に除外する
    if isinstance(thickness_mm, bool) or not isinstance(thickness_mm, (int, float)):
        raise ValueError("thickness_mm は数値で指定してください")
    if not (THICKNESS_MIN_MM <= thickness_mm <= THICKNESS_MAX_MM):
        raise ValueError("thickness_mm は 0.1 以上 10.0 以下で指定してください")


# {"責務":{"solder_joint_time":"部品の種類と基板の厚さから、こて先の温度（度）と一か所あたりの時間（秒）を求める"},"処理":["部品の種類を検査する","厚さを検査する","部品の種類から温度を選ぶ","厚さから時間を求め、切り上げで整数秒にする","表示用の文字列を作る"],"引数":{"part_type":"部品の種類（chip・lead・large のいずれか）","thickness_mm":"基板の厚さ（mm、0.1 以上 10.0 以下）"},"戻り値":{"temperature_c":"こて先の温度（度、整数）","seconds":"一か所あたりの時間（秒、整数）","display":"表示用の文字列"},"副作用":{},"エラー":{"ValueError":"部品の種類が未知、または厚さが数値でない・範囲外の時"},"補足":["厚さが大きいほど時間は長くなる","時間は切り上げなので、計算値より短くならない"]}
def solder_joint_time(part_type, thickness_mm):
    # 未知の部品の種類は温度を決められないので拒否する
    if part_type not in TEMPERATURE_BY_PART:
        raise ValueError("part_type は chip・lead・large のいずれかで指定してください")
    _check_thickness(thickness_mm)
    # 部品の種類から温度の段を選ぶ
    temperature = TEMPERATURE_BY_PART[part_type]
    # 基本時間に厚さ分の時間を足し、切り上げで整数秒にする
    seconds = math.ceil(BASE_SECONDS + SECONDS_PER_MM * thickness_mm)
    # 表示用の文字列を作る
    display = f"こて先 {temperature} 度・一か所 {seconds} 秒"
    return {"temperature_c": temperature, "seconds": seconds, "display": display}
