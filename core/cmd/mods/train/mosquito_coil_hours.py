# 蚊取り線香の使用時間を求める（U5224）。線香一巻の時間と風の強さを引数で受け取り、時間と分の辞書を返す。
# 外部への通信・ファイルへの保存・GPU は使わない。
# {"責務":{"module":"線香一巻の時間と風の強さから、使用できる時間（時間と分）を求める"},
#  "処理":["_check_number: 数値（真偽値と非有限値を除く）か確かめる","mosquito_coil_hours: 一巻の時間（分）に風の係数を掛け、分単位に切り捨てる"],
#  "補足":"設計書に無い値は次のとおり仮に決めた。一巻の時間は 0 より大きく 24 以下の数（時間）。風の強さは「弱」「中」「強」のみ受け付ける。小数の誤差を除くため、分に直した後に小数第 9 位で丸めてから切り捨てる。"}
import math

# 風の強さごとの係数（設計書の値）
_WIND_FACTORS = {"弱": 1.1, "中": 1.0, "強": 0.8}


# {"責務":{"_check_number":"値が数値（真偽値・非有限値ではない）か確かめる"},
#  "処理":["真偽値は数値として扱わない","int か float で、有限の値かを確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"なし":"問題が無ければ何も返さない"},
#  "エラー":"数値でない、または有限でない時は ValueError"}
def _check_number(value, name):
    # 真偽値は int の仲間だが、時間としては扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name}は有限の数値で指定してください")


# {"責務":{"mosquito_coil_hours":"線香一巻の時間と風の強さから、使用できる時間（時間と分）を求める"},
#  "処理":["入力の範囲を確かめる","風の強さから係数を選ぶ","一巻の時間を分に直し、係数を掛ける","小数第 9 位で丸めてから分単位に切り捨て、時間と分に分ける"],
#  "引数":{"coil_hours":"線香一巻の時間（時間、0 より大きく 24 以下の数）","wind":"風の強さ（「弱」「中」「強」のいずれか）"},
#  "戻り値":{"時間":"使用できる時間（整数）","分":"使用できる分（0〜59 の整数）","表示":"「X時間Y分」の形の文字列"},
#  "エラー":"一巻の時間が範囲外、風の強さが未知、または数値でない時は ValueError"}
def mosquito_coil_hours(coil_hours, wind):
    _check_number(coil_hours, "一巻の時間")
    if coil_hours <= 0 or coil_hours > 24:
        raise ValueError("一巻の時間は 0 より大きく 24 以下で指定してください")
    if not isinstance(wind, str) or wind not in _WIND_FACTORS:
        raise ValueError("風の強さは「弱」「中」「強」のいずれかで指定してください")

    # 一巻の時間を分に直し、風の係数を掛ける。誤差を除くため小数第 9 位で丸めてから切り捨てる
    factor = _WIND_FACTORS[wind]
    total_minutes = math.floor(round(coil_hours * 60 * factor, 9))

    # 分を時間と分に分け、「X時間Y分」の形にする
    hours, minutes = divmod(total_minutes, 60)
    return {"時間": hours, "分": minutes, "表示": f"{hours}時間{minutes}分"}
