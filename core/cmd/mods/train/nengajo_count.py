# 年賀状の枚数（U5421）。親戚と友人の人数から、必要な枚数を求める。
# 外部への通信・ファイルの読み書きは行わない。
# 判断: 人数は整数（bool を除く）だけを受け付ける。予備は（親戚 + 友人）の 10 パーセントを、整数の切り上げ（(合計 + 9) // 10）で求める。

# {"責務":{"_check_count":"人数が整数で、0 以上 500 以下かを確かめる"},
#  "処理":["bool を含む整数以外を拒否する","0 未満または 500 を超える値を拒否する"],
#  "引数":{"value":"人数","name":"エラー文に出す人数の名前"},
#  "エラー":"整数でない、または範囲外の時は ValueError"}
def _check_count(value, name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name}は整数で指定してください")
    if value < 0 or value > 500:
        raise ValueError(f"{name}は 0 以上 500 以下で指定してください")


# {"責務":{"nengajo_count":"親戚と友人の人数から、年賀状の必要な枚数を求める"},
#  "処理":["親戚と友人の人数を確かめる","（親戚 + 友人）の 10 パーセントを切り上げて予備とする","枚数 = 親戚 + 友人 + 予備を求める","単位（枚）と表示の文を添える"],
#  "引数":{"relatives":"親戚の人数（0〜500）","friends":"友人の人数（0〜500）"},
#  "戻り値":{"count":"必要な枚数（枚）","unit":"単位（枚）","text":"表示の文"},
#  "エラー":"人数が整数でない、または範囲外の時は ValueError"}
def nengajo_count(relatives, friends):
    # 二つの人数をそれぞれ確かめる
    _check_count(relatives, "親戚の人数")
    _check_count(friends, "友人の人数")
    total = relatives + friends
    # 予備は合計の 10 パーセントを切り上げる
    spare = (total + 9) // 10
    count = total + spare
    return {"count": count, "unit": "枚", "text": f"年賀状は {count} 枚です"}
