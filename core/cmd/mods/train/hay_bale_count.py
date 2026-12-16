#!/usr/bin/env python3
# 家畜の期間に必要な干し草の梱数（切り上げ）を求める純粋な計算。外部接続・ファイル入出力・GPU は使わない。
# 設計書に具体値が無いため、次の値を仮に決めた（後で設計書へ反映する）。
#   - 家畜の頭数: 1 以上 1000 以下の整数
#   - 日数: 1 以上 366 以下の整数
#   - 一頭一日の量（キログラム）: 0.1 以上 50.0 以下
#   - 一梱の重さ（キログラム）: 1 以上 200 以下
#   - 必要な量は頭数と日数と一頭一日の量を掛け、一梱の重さで割って切り上げる
#   - 十進数で計算し、浮動小数点の誤差で梱数が一つずれないようにする
# {"責務":{"hay_bale_count":"頭数・日数・一頭一日の量・一梱の重さから、必要な干し草の梱数を切り上げで求める"},
#  "処理":["入力を検査する","頭数・日数・一頭一日の量を掛けて必要な量（キログラム）を求める","必要な量を一梱の重さで割って切り上げる","表示用の文字列を作る"],
#  "引数":[],"戻り値":[],"副作用":{}}
import math
from decimal import Decimal

# 各値の許容範囲
HEAD_MIN = 1
HEAD_MAX = 1000
DAYS_MIN = 1
DAYS_MAX = 366
KG_PER_HEAD_DAY_MIN = 0.1
KG_PER_HEAD_DAY_MAX = 50.0
BALE_KG_MIN = 1
BALE_KG_MAX = 200


# {"責務":{"_check_int_in_range":"値が範囲内の整数であることを検査する"},"処理":["bool を除外して int か確かめる","範囲内か確かめる"],"引数":{"name":"引数名（エラー文に使う）","value":"検査する値","low":"許容の下限","high":"許容の上限"},"戻り値":{"なし":"検査に通れば何も返さない"},"副作用":{},"エラー":{"ValueError":"整数でない、または範囲外の時"},"補足":["真偽値は整数として扱わない"]}
def _check_int_in_range(name, value, low, high):
    # 真偽値は int の部分型なので、先に除外する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} は整数で指定してください")
    if not (low <= value <= high):
        raise ValueError(f"{name} は {low} 以上 {high} 以下で指定してください")


# {"責務":{"_check_number_in_range":"値が範囲内の数値であることを検査する"},"処理":["bool を除外して数値か確かめる","範囲内か確かめる"],"引数":{"name":"引数名（エラー文に使う）","value":"検査する値","low":"許容の下限","high":"許容の上限"},"戻り値":{"なし":"検査に通れば何も返さない"},"副作用":{},"エラー":{"ValueError":"数値でない、または範囲外の時"},"補足":["真偽値は数値として扱わない"]}
def _check_number_in_range(name, value, low, high):
    # 真偽値は int の部分型なので、先に除外する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} は数値で指定してください")
    if not (low <= value <= high):
        raise ValueError(f"{name} は {low} 以上 {high} 以下で指定してください")


# {"責務":{"hay_bale_count":"頭数・日数・一頭一日の量・一梱の重さから、必要な干し草の梱数を切り上げで求める"},"処理":["各引数を検査する","頭数・日数・一頭一日の量を十進数で掛けて必要な量（キログラム）を求める","必要な量を一梱の重さで割り、切り上げで整数梱にする","表示用の文字列を作る"],"引数":{"head_count":"家畜の頭数（1 以上 1000 以下の整数）","days":"日数（1 以上 366 以下の整数）","kg_per_head_day":"一頭一日の量（キログラム、0.1 以上 50.0 以下）","bale_kg":"一梱の重さ（キログラム、1 以上 200 以下）"},"戻り値":{"bales":"必要な梱数（整数、切り上げ）","display":"表示用の文字列"},"副作用":{},"エラー":{"ValueError":"頭数・日数が整数でない、または数値の引数が数値でない・範囲外の時"},"補足":["必要な量がちょうど梱の重さの倍数なら、その梱数になる"]}
def hay_bale_count(head_count, days, kg_per_head_day, bale_kg):
    # 各引数が正しい型と範囲かを先に確かめる
    _check_int_in_range("head_count", head_count, HEAD_MIN, HEAD_MAX)
    _check_int_in_range("days", days, DAYS_MIN, DAYS_MAX)
    _check_number_in_range("kg_per_head_day", kg_per_head_day, KG_PER_HEAD_DAY_MIN, KG_PER_HEAD_DAY_MAX)
    _check_number_in_range("bale_kg", bale_kg, BALE_KG_MIN, BALE_KG_MAX)
    # 十進数で掛けて必要な量（キログラム）を求める
    needed_kg = Decimal(head_count) * Decimal(days) * Decimal(str(kg_per_head_day))
    # 一梱の重さで割り、切り上げで整数梱にする
    bales = math.ceil(needed_kg / Decimal(str(bale_kg)))
    # 表示用の文字列を作る
    display = f"干し草 {bales} 梱（必要量 {needed_kg} キログラム）"
    return {"bales": bales, "display": display}
