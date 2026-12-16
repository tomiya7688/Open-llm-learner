# 肌の型と紫外線の指数から日焼けまでの時間（分）の目安を出す（U4621）。肌の型・紫外線の指数・基準時間の表を引数で受け取り、分を返す。
# 外部への通信・保存は行わない。基準時間の値は設計に無いため、呼び出し側が表で渡す。
# {"責務":{"module":"肌の型の基準時間を紫外線の指数で割り、日焼けまでの分数を求める"},
#  "処理":["_check_skin_type: 肌の型が一から六の整数か確かめる","_check_index: 紫外線の指数が正の数か確かめる","_check_base_table: 基準時間の表が一から六を全て持ち、正の数か確かめる","minutes_to_burn: 基準時間を指数で割る"],
#  "補足":"基準時間の値は推測で補わない。表に無い肌の型は拒否する。"}


# {"責務":{"_check_skin_type":"肌の型が一から六の整数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か確かめる","1 以上 6 以下か確かめる"],
#  "引数":{"skin_type":"肌の型（一から六の整数）"},
#  "戻り値":{"skin_type":"確かめた肌の型（そのまま返す）"},
#  "エラー":"整数でない、または一から六の外の時は ValueError"}
def _check_skin_type(skin_type):
    # bool は整数として扱わない（True を 1 と誤認しないため）
    if isinstance(skin_type, bool) or not isinstance(skin_type, int):
        raise ValueError("肌の型は整数で指定してください")
    if skin_type < 1 or skin_type > 6:
        raise ValueError("肌の型は一から六の整数にしてください")
    return skin_type


# {"責務":{"_check_index":"紫外線の指数が数値で、0 より大きい有限の数か確かめ、不正なら拒否する"},
#  "処理":["bool を除く int か float か確かめる","有限で 0 より大きいか確かめる"],
#  "引数":{"uv_index":"紫外線の指数"},
#  "戻り値":{"uv_index":"確かめた指数（そのまま返す）"},
#  "エラー":"数値でない、0 以下、または有限でない時は ValueError"}
def _check_index(uv_index):
    if isinstance(uv_index, bool) or not isinstance(uv_index, (int, float)):
        raise ValueError("紫外線の指数は数値で指定してください")
    # NaN と無限大を拒否する（NaN は自分自身と等しくない）
    if uv_index != uv_index or uv_index in (float("inf"), float("-inf")) or uv_index <= 0:
        raise ValueError("紫外線の指数は 0 より大きい有限の数にしてください")
    return uv_index


# {"責務":{"_check_base_table":"肌の型ごとの基準時間の表が一から六の全てを持ち、各値が正の数か確かめる"},
#  "処理":["表が辞書か確かめる","一から六の各キーがあるか確かめる","各値を _check_index と同じ基準で確かめる"],
#  "引数":{"base_minutes_by_type":"肌の型（キー）から基準時間（分、正の数）への辞書"},
#  "戻り値":{"base_minutes_by_type":"確かめた表（そのまま返す）"},
#  "エラー":"表でない、キーが足りない、または値が正の数でない時は ValueError"}
def _check_base_table(base_minutes_by_type):
    if not isinstance(base_minutes_by_type, dict):
        raise ValueError("基準時間の表は辞書で指定してください")
    for skin_type in range(1, 7):
        if skin_type not in base_minutes_by_type:
            raise ValueError("基準時間の表に肌の型 " + str(skin_type) + " がありません")
        _check_index(base_minutes_by_type[skin_type])
    return base_minutes_by_type


# {"責務":{"minutes_to_burn":"肌の型の基準時間を紫外線の指数で割り、日焼けまでの分数を返す"},
#  "処理":["肌の型・指数・基準時間の表を確かめる","表から肌の型の基準時間を取り出す","基準時間を指数で割る"],
#  "引数":{"skin_type":"肌の型（一から六の整数）","uv_index":"紫外線の指数（0 より大きい数）","base_minutes_by_type":"肌の型ごとの基準時間（分）の辞書"},
#  "戻り値":"日焼けまでの時間の目安（分、丸めない浮動小数）",
#  "エラー":"肌の型が一から六の外、指数が 0 以下、または表が不正な時は ValueError"}
def minutes_to_burn(skin_type, uv_index, base_minutes_by_type):
    _check_skin_type(skin_type)
    _check_index(uv_index)
    _check_base_table(base_minutes_by_type)

    # 肌の型に対応する基準時間を取り出し、紫外線の指数で割る
    base = base_minutes_by_type[skin_type]
    return base / uv_index
