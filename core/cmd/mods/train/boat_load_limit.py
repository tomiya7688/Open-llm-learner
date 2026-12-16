# 小型ボートの積載上限を求める（U5223）。船の定員・平均の重さ・乗る人の数・荷物の重さを引数で受け取る。
# 外部への通信・ファイルへの保存・GPU は使わない。
# {"責務":{"module":"定員と平均の重さから積載上限を求め、乗る人と荷物を引いて残りと判定を返す"},
#  "処理":["_check_number: 数値（真偽値と非有限値を除く）か確かめる","boat_load_limit: 定員×平均の重さから、乗る人の合計と荷物を引く"],
#  "補足":"設計書に無い値は次のとおり仮に決めた。定員は 1 以上の整数、乗る人は 0 以上で定員以下の整数、平均の重さは 0 より大きい数、荷物は 0 以上の数。残りは切り捨てて整数のキログラムにする（超過側に寄せないため小数は下へ）。"}
import math


# {"責務":{"_check_number":"値が数値（真偽値・非有限値ではない）か確かめる"},
#  "処理":["真偽値は数値として扱わない","int か float で、有限の値かを確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"なし":"問題が無ければ何も返さない"},
#  "エラー":"数値でない、または有限でない時は ValueError"}
def _check_number(value, name):
    # 真偽値は int の仲間だが、重さや人数としては扱わない
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name}は数値で指定してください")
    if not math.isfinite(value):
        raise ValueError(f"{name}は有限の数値で指定してください")


# {"責務":{"boat_load_limit":"定員と平均の重さから積載上限を求め、乗る人と荷物を引いて残りと判定を返す"},
#  "処理":["入力の範囲を確かめる","定員に平均の重さを掛けて上限を求める","上限から乗る人の合計と荷物を引く","残りが負なら超過、そうでなければ積載可と判定し、残りを切り捨てて整数にする"],
#  "引数":{"capacity_persons":"船の定員（人、1 以上の整数）","avg_kg":"一人あたりの平均の重さ（キログラム、0 より大きい数）","riders":"乗る人の数（人、0 以上で定員以下の整数）","cargo_kg":"荷物の重さ（キログラム、0 以上の数）"},
#  "戻り値":{"残り_kg":"荷物をさらに積める重さ（整数のキログラム、負なら超過分）","判定":"「積載可」または「超過」"},
#  "エラー":"定員が 1 未満、乗る人が範囲外、平均の重さが 0 以下、荷物が負、または数値でない時は ValueError"}
def boat_load_limit(capacity_persons, avg_kg, riders, cargo_kg):
    _check_number(capacity_persons, "定員")
    _check_number(avg_kg, "平均の重さ")
    _check_number(riders, "乗る人の数")
    _check_number(cargo_kg, "荷物の重さ")
    if capacity_persons < 1 or capacity_persons != int(capacity_persons):
        raise ValueError("定員は 1 以上の整数で指定してください")
    if avg_kg <= 0:
        raise ValueError("平均の重さは 0 より大きい値で指定してください")
    if riders < 0 or riders > capacity_persons or riders != int(riders):
        raise ValueError("乗る人の数は 0 以上で定員以下の整数で指定してください")
    if cargo_kg < 0:
        raise ValueError("荷物の重さは 0 以上で指定してください")

    # 上限から乗る人の合計と荷物を引く
    limit_kg = int(capacity_persons) * avg_kg
    remaining_raw = limit_kg - int(riders) * avg_kg - cargo_kg

    # 負なら超過。残りは切り捨てて整数のキログラムにする（小数の誤差 1e-9 kg は無視する）
    judgement = "超過" if remaining_raw < 0 else "積載可"
    return {"残り_kg": math.floor(remaining_raw + 1e-9), "判定": judgement}
