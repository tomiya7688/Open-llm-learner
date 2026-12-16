# 階段の蹴上げと踏面（U5218）。階段の高さと段数から蹴上げを求め、蹴上げと踏面の和が範囲に入るかを確かめる。
# 外部への通信・ファイルの読み書きは行わない。
# 判断（仮）: 設計書に踏面の式が無いため、踏面は引数 tread_mm で指定し、既定値を 300 ミリメートル（標準的な踏面の目安）とする。
# 判断（仮）: 蹴上げは高さを段数で割った値で、範囲の確かめは丸める前の値で行う。戻り値は小数第一位に丸める。
# 判断（仮）: 高さ・踏面は正の有限の数に限る。段数は 1 以上の整数に限る。

import math


# {"責務":{"_require_positive_number":"正の有限の数かを確かめる"},
#  "処理":["bool と数値以外を拒否する","有限でない値を拒否する","0 以下を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"value":"確かめた値"},
#  "エラー":"数値でない・有限でない・0 以下の時は ValueError"}
def _require_positive_number(value, name):
    # bool は数値の部分型だが、寸法としては拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name}は有限の数値で指定してください")
    if value <= 0:
        raise ValueError(f"{name}は 0 より大きい値で指定してください")
    return value


# {"責務":{"_require_int":"整数で、下限以上の値かを確かめる"},
#  "処理":["bool と整数以外を拒否する","下限より小さい値を拒否する"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名","minimum":"許す最小の値"},
#  "戻り値":{"value":"確かめた整数"},
#  "エラー":"整数でない・下限未満の時は ValueError"}
def _require_int(value, name, minimum):
    # bool は整数の部分型だが、段数としては拒否する
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name}は整数で指定してください")
    if value < minimum:
        raise ValueError(f"{name}は {minimum} 以上で指定してください")
    return value


# {"責務":{"stair_riser":"階段の高さと段数から蹴上げと踏面を求め、蹴上げと踏面の和が 450 から 650 ミリメートルに入るかを確かめる"},
#  "処理":["高さ・踏面を正の数として、段数を整数として確かめる","高さを段数で割って蹴上げを求める","蹴上げと踏面の和が 450 から 650 の範囲かを確かめ、範囲外は拒否する","蹴上げを小数第一位に丸めて返す"],
#  "引数":{"height_mm":"階段の高さ（ミリメートル）、正の数","steps":"段数、1 以上の整数","tread_mm":"踏面（ミリメートル）、正の数。省略時は 300"},
#  "戻り値":{"riser_mm":"蹴上げ（ミリメートル）、小数第一位までの float","tread_mm":"踏面（ミリメートル）"},
#  "エラー":"引数が型不正・範囲外の時、蹴上げと踏面の和が 450 から 650 の範囲外の時は ValueError",
#  "補足":["範囲は両端を含む"]}
def stair_riser(height_mm, steps, tread_mm=300):
    # 入力を確かめる
    height = _require_positive_number(height_mm, "階段の高さ")
    step_count = _require_int(steps, "段数", 1)
    tread = _require_positive_number(tread_mm, "踏面")
    # 蹴上げは高さを段数で割る（範囲の確かめに丸める前の値を使う）
    riser_exact = height / step_count
    # 蹴上げと踏面の和が範囲外なら、階段として使えないので拒否する
    if not (450 <= riser_exact + tread <= 650):
        raise ValueError("蹴上げと踏面の和は 450 から 650 ミリメートルの範囲で指定してください")
    return round(riser_exact, 1), tread


# {"責務":{"stair_riser_text":"蹴上げと踏面を、表示用の文字列にする"},
#  "処理":["蹴上げと踏面を読み、「蹴上げ X ミリメートル、踏面 Y ミリメートル」の形の文字列にする"],
#  "引数":{"riser_mm":"蹴上げ（ミリメートル）","tread_mm":"踏面（ミリメートル）"},
#  "戻り値":{"text":"「蹴上げ X ミリメートル、踏面 Y ミリメートル」の形の文字列"},
#  "エラー":"特になし（値は stair_riser が作ったものを前提とする）",
#  "補足":["単位は文字で明示する"]}
def stair_riser_text(riser_mm, tread_mm):
    # 蹴上げと踏面を、単位を付けて並べる
    return f"蹴上げ {riser_mm} ミリメートル、踏面 {tread_mm} ミリメートル"
