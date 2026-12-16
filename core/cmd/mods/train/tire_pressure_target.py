# 車のタイヤの目標の空気圧を求める（U5225）。荷重・乗る人の数・路面を引数で受け取り、前後輪の値の辞書を返す。
# 外部への通信・ファイルへの保存・GPU は使わない。
# {"責務":{"module":"荷重・乗る人の数・路面から、前後輪の目標の空気圧（キロパスカル）を求める"},
#  "処理":["_check_number: 数値（真偽値と非有限値を除く）か確かめる","tire_pressure_target: 基準 240 に増分を足し、雪なら 10 下げ、200〜350 に収める"],
#  "補足":"設計書に無い値は次のとおり仮に決めた。乗る人は 0〜10 人の整数、荷重は 0 以上 3000 キログラム以下。増分は乗る人一人あたり 5 キロパスカルと、荷重 100 キログラムごとに 5 キロパスカル（切り捨て）の合計とする。前輪と後輪は同じ値にする。"}
import math

# 設計書の基準の値と範囲（キロパスカル）
_BASE_KPA = 240
_MIN_KPA = 200
_MAX_KPA = 350

# 仮の増分（キロパスカル）。乗る人一人あたり、荷重 100 キログラムごとに加える
_PER_RIDER_KPA = 5
_PER_LOAD_STEP_KPA = 5


# {"責務":{"_check_number":"値が数値（真偽値・非有限値ではない）か確かめる"},
#  "処理":["真偽値は数値として扱わない","int か float で、有限の値かを確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"なし":"問題が無ければ何も返さない"},
#  "エラー":"数値でない、または有限でない時は ValueError"}
def _check_number(value, name):
    # 真偽値は int の仲間だが、荷重や人数としては扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name}は有限の数値で指定してください")


# {"責務":{"tire_pressure_target":"荷重・乗る人の数・路面から、前後輪の目標の空気圧を求める"},
#  "処理":["入力の範囲を確かめる","基準の 240 に乗る人と荷重による増分を足す","雪の路面なら 10 下げる","200〜350 の範囲に収める"],
#  "引数":{"load_kg":"車の荷重（キログラム、0 以上 3000 以下の数）","riders":"乗る人の数（人、0〜10 の整数）","road":"路面（「一般」または「雪」）"},
#  "戻り値":{"前輪_kPa":"前輪の目標の空気圧（キロパスカル、整数）","後輪_kPa":"後輪の目標の空気圧（キロパスカル、整数）","表示":"「前輪 X / 後輪 Y キロパスカル」の形の文字列"},
#  "エラー":"荷重が範囲外、乗る人が範囲外、路面が未知、または数値でない時は ValueError"}
def tire_pressure_target(load_kg, riders, road):
    _check_number(load_kg, "荷重")
    _check_number(riders, "乗る人の数")
    if load_kg < 0 or load_kg > 3000:
        raise ValueError("荷重は 0 以上 3000 キログラム以下で指定してください")
    if isinstance(riders, float) or riders < 0 or riders > 10:
        raise ValueError("乗る人の数は 0〜10 の整数で指定してください")
    if road not in ("一般", "雪"):
        raise ValueError("路面は「一般」か「雪」で指定してください")

    # 基準に、乗る人と荷重による増分を足す（荷重は 100 キログラムごとに切り捨てて数える）
    increment = int(riders) * _PER_RIDER_KPA + math.floor(load_kg / 100) * _PER_LOAD_STEP_KPA
    pressure = _BASE_KPA + increment

    # 雪の路面なら 10 下げ、設計書の範囲 200〜350 に収める
    if road == "雪":
        pressure -= 10
    pressure = min(max(pressure, _MIN_KPA), _MAX_KPA)

    # 前輪と後輪は同じ値にし、表示の形を作る
    return {
        "前輪_kPa": pressure,
        "後輪_kPa": pressure,
        "表示": f"前輪 {pressure} / 後輪 {pressure} キロパスカル",
    }
