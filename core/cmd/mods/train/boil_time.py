# 卵の大きさと好みの固さから茹で時間（分）の目安を求める（U4606）。
# 基準時間の表と固さの加算の表は呼び出し側が引数で渡す。設計書に数値が無いため、この関数は値を補わない。
# 外部への通信・保存は行わない。
# {"責務":{"module":"卵の茹で時間を、呼び出し側の表から引いて求める"},
#  "処理":["_check_table: 表が辞書で、値が有効な数か確かめる","boil_minutes: 大きさと固さが表にあるか確かめ、基準時間に加算を足す"],
#  "補足":"表に無い大きさや固さは ValueError で拒否する。結果は表の値の和をそのまま返す。"}
import math


# {"責務":{"_check_table":"表が辞書で、値が有効な数であることを確かめる"},
#  "処理":["辞書か確かめる","各値が bool を除く数で、有限かつ条件を満たすか確かめる"],
#  "引数":{"table":"確かめる表（キーは名前、値は分）","name":"エラー文に出す表の名前","allow_zero":"値に 0 を認めるか"},
#  "戻り値":{"table":"確かめた表（そのまま返す）"},
#  "エラー":"表が辞書でない、値が数でない、有限でない、または条件に合わない時は ValueError"}
def _check_table(table, name, allow_zero):
    if not isinstance(table, dict):
        raise ValueError(name + "の表は辞書で指定してください")
    for key, value in table.items():
        # 値は bool を除く数で、有限であることを確かめる
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(name + "の値は数値で指定してください")
        if not math.isfinite(value):
            raise ValueError(name + "の値は有限の数にしてください")
        # 基準時間は正の数、加算は 0 以上の数とする
        if value < 0 or (value == 0 and not allow_zero):
            raise ValueError(name + "の値が範囲外です")
    return table


# {"責務":{"boil_minutes":"卵の大きさと固さから茹で時間（分）を表の値で求めて返す"},
#  "処理":["大きさと固さの表を確かめる","大きさが基準時間の表にあるか確かめる","固さが加算の表にあるか確かめる","基準時間と加算を足して返す"],
#  "引数":{"size":"卵の大きさの名前（表のキー）","firmness":"好みの固さの名前（表のキー）","size_base_minutes":"大きさごとの基準時間（分、正の数の辞書）","firmness_add_minutes":"固さごとの加算時間（分、0 以上の数の辞書）"},
#  "戻り値":{"minutes":"茹でる時間（分）。基準時間と加算の和"},
#  "エラー":"表が不正、または大きさか固さが表に無い時は ValueError"}
def boil_minutes(size, firmness, size_base_minutes, firmness_add_minutes):
    # 二つの表を先に確かめ、不正な表で計算しないようにする
    _check_table(size_base_minutes, "基準時間", allow_zero=False)
    _check_table(firmness_add_minutes, "加算時間", allow_zero=True)

    # 大きさが基準時間の表にあるか確かめる（表に無い時は推測せず拒否する）
    if not isinstance(size, str) or size not in size_base_minutes:
        raise ValueError("卵の大きさが表にありません")

    # 固さが加算の表にあるか確かめる
    if not isinstance(firmness, str) or firmness not in firmness_add_minutes:
        raise ValueError("固さが表にありません")

    # 基準時間に固さの加算を足す
    return size_base_minutes[size] + firmness_add_minutes[firmness]
