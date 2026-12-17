# 寄付の目標達成率を求める（U5315）。目標の額と集まった額を引数で受け取り、達成率（％）と残りの額（円）を返す。
# 外部への通信・ファイルI/O・保存は行わない。
# 判断: 達成率は小数第一位を四捨五入し、半数は上へ丸める。Fraction で厳密に計算して誤差を避ける。
# {"責務":{"module":"目標の額と集まった額から寄付の達成率と残りの額を求める"},
#  "処理":["額の型と範囲を検査する","達成率を有理数で求め、小数第一位に四捨五入する","残りの額を 0 未満なら 0 にする"],
#  "補足":"達成率に上限は設けない（目標を超えた時は 100 を超える）。"}
from fractions import Fraction
import math


# {"責務":{"donation_progress":"目標の額と集まった額から達成率と残りの額を求める"},
#  "処理":["目標が 1 以上の整数か確かめる","集まった額が 0 以上の整数か確かめる","達成率 = 集まった額 ÷ 目標 × 100 を小数第一位に四捨五入する","残り = 目標 − 集まった額を 0 未満なら 0 にする"],
#  "引数":{"goal":"目標の額（円・1 以上の整数）","collected":"集まった額（円・0 以上の整数）"},
#  "戻り値":{"達成率":"達成率（％・小数第一位までの数）","残り":"残りの額（円・0 以上の整数）"},
#  "エラー":"整数でない、目標が 0 以下、または集まった額が負の時は ValueError"}
def donation_progress(goal, collected):
    # bool は整数として扱わず、拒否する
    if isinstance(goal, bool) or not isinstance(goal, int) or goal < 1:
        raise ValueError("目標の額は 1 以上の整数（円）で指定してください")
    if isinstance(collected, bool) or not isinstance(collected, int) or collected < 0:
        raise ValueError("集まった額は 0 以上の整数（円）で指定してください")
    # 達成率 × 10 = 集まった額 × 1000 ÷ 目標。半数は上へ丸めて十分の一の位の整数にする
    tenths = math.floor(Fraction(collected * 1000, goal) + Fraction(1, 2))
    rate = tenths / 10
    remaining = max(goal - collected, 0)
    return {"達成率": rate, "残り": remaining}


# {"責務":{"donation_progress_label":"達成率と残りの額を表示用の文字列にする"},
#  "処理":["達成率を小数第一位の「％」付きにする","残りの額を「円」付きにする"],
#  "引数":{"result":"donation_progress の戻り値（達成率と残りの辞書）"},
#  "戻り値":{"label":"表示用の文字列（例: 達成率 33.3%・残り 667円）"},
#  "エラー":"辞書に必要な項目が無い、または値が範囲外の時は ValueError"}
def donation_progress_label(result):
    # 必要な項目が無い入力は推測せずに拒否する
    if not isinstance(result, dict) or "達成率" not in result or "残り" not in result:
        raise ValueError("達成率と残りを持つ辞書で指定してください")
    rate = result["達成率"]
    remaining = result["残り"]
    if isinstance(remaining, bool) or not isinstance(remaining, int) or remaining < 0:
        raise ValueError("残りの額は 0 以上の整数（円）で指定してください")
    if isinstance(rate, bool) or not isinstance(rate, (int, float)) or rate < 0:
        raise ValueError("達成率は 0 以上の数（％）で指定してください")
    return f"達成率 {rate:.1f}%・残り {remaining}円"
