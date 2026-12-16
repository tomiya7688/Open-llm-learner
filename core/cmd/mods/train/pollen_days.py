# 花粉の飛散の日の割合を求める（U4515）。日ごとに飛散が多いかの真偽の一覧を受け取り、割合（百分率、整数）を返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"日ごとの飛散の真偽の一覧から飛散の日の割合（百分率）を求める"},
#  "処理":["pollen_day_ratio: 一覧が空でないか、各値が真偽値か確かめ、割合を百分率の整数にする"],
#  "補足":"割合は小数第一位以下を四捨五入（0.5 は切り上げ）して整数にする。"}


# {"責務":{"pollen_day_ratio":"日ごとの飛散の真偽の一覧から、飛散の日の割合（百分率、整数）を求める"},
#  "処理":["一覧が空でないか確かめる","各値が真偽値か確かめる","飛散の日の数から百分率を求め、四捨五入して整数にする"],
#  "引数":{"flags":"日ごとに飛散が多いかどうかの真偽値の一覧"},
#  "戻り値":{"int":"飛散の日の割合（百分率、0 から 100 の整数）"},
#  "エラー":"一覧でない、空の一覧、真偽値でない値を含む時は ValueError"}
def pollen_day_ratio(flags):
    # 一覧でない入力は推測せずに拒否する
    if not isinstance(flags, (list, tuple)):
        raise ValueError("飛散の判定は一覧で指定してください")
    if len(flags) == 0:
        raise ValueError("飛散の判定の一覧が空です")

    # 真偽値以外（1 や "yes" など）は推測せずに拒否する
    for value in flags:
        if not isinstance(value, bool):
            raise ValueError("飛散の判定は真偽値で指定してください")

    # 四捨五入（0.5 は切り上げ）を整数の計算で行う
    count = sum(1 for value in flags if value)
    total = len(flags)
    return (count * 200 + total) // (total * 2)
