# 日照時間を合計する（U4514）。日ごとの日照時間（分）の一覧を受け取り、合計の時間と分を返す。
# 外部への通信・保存は行わない。
# {"責務":{"module":"日ごとの日照時間（分）の一覧から合計を時間と分に分けて求める"},
#  "処理":["sunshine_hours: 一覧が一覧形式か、各値が 0 以上の整数かを確かめ、合計を時間と分に分ける"],
#  "補足":"空の一覧は合計 0 時間 0 分とする。"}


# {"責務":{"sunshine_hours":"日ごとの日照時間（分）の一覧から合計を時間と分に分けて返す"},
#  "処理":["一覧かを確かめる","各値が 0 以上の整数か確かめる","合計の分を 60 で割り、商を時間、余りを分とする"],
#  "引数":{"daily_minutes":"日ごとの日照時間（分）の一覧（0 以上の整数）"},
#  "戻り値":{"時間":"合計の時間（整数）","分":"合計の分のうち 60 未満の分（整数）"},
#  "エラー":"一覧でない、値が整数でない、負の値の時は ValueError"}
def sunshine_hours(daily_minutes):
    # 一覧でない入力は推測せずに拒否する
    if not isinstance(daily_minutes, (list, tuple)):
        raise ValueError("日照時間は一覧で指定してください")

    # 各値は分の整数でなければならない（小数や bool は拒否する）
    total = 0
    for value in daily_minutes:
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("日照時間は整数の分で指定してください")
        if value < 0:
            raise ValueError("日照時間は 0 以上で指定してください")
        total += value

    # 合計の分を時間と分に分ける
    return {"時間": total // 60, "分": total % 60}
