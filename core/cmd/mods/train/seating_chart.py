# 人数と卓の定員から座席の配置表を作る（U5222）。人数と定員を引数で受け取り、卓ごとの人数の一覧を返す。
# 外部への通信・ファイルへの保存・GPU は使わない。
# {"責務":{"module":"人数と卓の定員から、卓ごとの人数の一覧を作る"},
#  "処理":["_check_int: 整数（真偽値を除く）か確かめる","seating_chart: 卓の数を切り上げで求め、人数を卓に差が一人以内になるよう割り振る"],
#  "補足":"設計書に無い値は次のとおり仮に決めた。人数は 0 以上の整数、定員は 1 以上の整数。人数が 0 の時は空の一覧を返す。余った人は前の卓から一人ずつ増やす。"}
import math


# {"責務":{"_check_int":"値が整数（真偽値ではない）か確かめる"},
#  "処理":["真偽値は整数として扱わない","int かどうかを確かめる"],
#  "引数":{"value":"確かめる値","name":"エラー文に出す項目名"},
#  "戻り値":{"なし":"問題が無ければ何も返さない"},
#  "エラー":"整数でない時は ValueError"}
def _check_int(value, name):
    # 真偽値は int の仲間だが、人数や定員としては扱わない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name}は整数で指定してください")


# {"責務":{"seating_chart":"人数と卓の定員から、卓ごとの人数の一覧を作る"},
#  "処理":["入力の範囲を確かめる","卓の数を人数÷定員の切り上げで求める","人数を卓の数で割り、余りの人数は前の卓から一人ずつ増やす"],
#  "引数":{"people":"人数（0 以上の整数）","capacity":"卓の定員（1 以上の整数）"},
#  "戻り値":{"卓ごとの人数":"卓の順に並んだ人数の整数の一覧（単位は人）。人数が 0 なら空の一覧"},
#  "エラー":"人数が負、定員が 0 以下、または整数でない時は ValueError"}
def seating_chart(people, capacity):
    _check_int(people, "人数")
    _check_int(capacity, "定員")
    if people < 0:
        raise ValueError("人数は 0 以上で指定してください")
    if capacity < 1:
        raise ValueError("定員は 1 以上で指定してください")
    if people == 0:
        return []

    # 卓の数は、定員で割って切り上げた数
    tables = math.ceil(people / capacity)

    # 人数を卓の数で等分し、余りは前の卓から一人ずつ増やす（差は一人以内）
    base, remainder = divmod(people, tables)
    return [base + 1 if index < remainder else base for index in range(tables)]
