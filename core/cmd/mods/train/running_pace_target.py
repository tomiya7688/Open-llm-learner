# 目標の時間から一キロメートルあたりのペースを求める（U5221）。距離と目標の時間を引数で受け取り、結果を辞書で返す。
# 外部への通信・ファイルへの保存・GPU は使わない。
# {"責務":{"module":"距離と目標の時間から一キロメートルあたりのペース（分と秒）を求める"},
#  "処理":["_check_number: 数値として有効か（真偽値と非有限値を除く）確かめる","running_pace_target: 目標の秒数を距離で割り、秒単位で切り捨てる"],
#  "補足":"設計書に無い値は次のとおり仮に決めた。分は 0 以上の整数、秒は 0〜59 の整数。距離は 0 より大きい値のみ。目標の合計が 0 秒なら拒否する。"}
import math


# {"責務":{"_check_number":"値が数値（真偽値・非有限値ではない）か確かめる"},
#  "処理":["真偽値は数値として扱わない","int か float で、有限の値かを確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"なし":"問題が無ければ何も返さない"},
#  "エラー":"数値でない、または有限でない時は ValueError"}
def _check_number(value, name):
    # 真偽値は int の仲間だが、数量としては扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name}は有限の数値で指定してください")


# {"責務":{"running_pace_target":"距離と目標の時間から一キロメートルあたりのペース（分と秒）を求める"},
#  "処理":["入力の範囲を確かめる","目標の時間を秒に直す","秒数を距離で割り、秒単位で切り捨てる","分と秒に分けて表示用の文字列を作る"],
#  "引数":{"distance_km":"距離（キロメートル、0 より大きい数）","minutes":"目標の時間の分（0 以上の整数）","seconds":"目標の時間の秒（0〜59 の整数）"},
#  "戻り値":{"分":"ペースの分（整数）","秒":"ペースの秒（0〜59 の整数）","表示":"「分分秒秒/km」の形の文字列"},
#  "エラー":"距離が 0 以下、分や秒の範囲外、または目標の合計が 0 秒の時は ValueError"}
def running_pace_target(distance_km, minutes, seconds):
    _check_number(distance_km, "距離")
    _check_number(minutes, "分")
    _check_number(seconds, "秒")
    if distance_km <= 0:
        raise ValueError("距離は 0 より大きい値で指定してください")
    if minutes < 0 or minutes != int(minutes):
        raise ValueError("分は 0 以上の整数で指定してください")
    if seconds < 0 or seconds > 59 or seconds != int(seconds):
        raise ValueError("秒は 0〜59 の整数で指定してください")

    # 目標の時間を秒にし、距離で割って秒単位で切り捨てる
    total_seconds = int(minutes) * 60 + int(seconds)
    if total_seconds == 0:
        raise ValueError("目標の時間は 0 秒より大きくしてください")
    pace_seconds = math.floor(total_seconds / distance_km)

    # ペースを分と秒に分け、「分分秒秒/km」の形にする
    pace_minutes, pace_rest = divmod(pace_seconds, 60)
    display = f"{pace_minutes}分{pace_rest:02d}秒/km"
    return {"分": pace_minutes, "秒": pace_rest, "表示": display}
