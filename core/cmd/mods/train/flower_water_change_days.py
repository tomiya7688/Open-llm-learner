# 切り花の水替えの間隔を求める（U5415）。室温（摂氏）を受け取り、水を替える間隔（日）を返す。
# 判断: 表示は「N 日」とする。室温の境目（25 度・15 度）は設計書どおり、その温度を含めて上の区分に入れる。
# 外部への通信・ファイルI/Oは行わない。
# {"責務":{"module":"室温から水替えの間隔を区分で決め、表示文を作る"},
#  "処理":["_check_temp: 室温が数値で −10〜45 度の範囲か検査する","flower_water_change_days: 25 度以上は 1 日、15 度以上は 2 日、それ未満は 3 日とする","flower_water_change_days_display: 日数に単位を付けた表示文を作る"],
#  "補足":"室温が高いほど水が傷みやすいので、間隔を短くする。"}

# 室温の範囲（摂氏）と区分の境目
_TEMP_MIN = -10
_TEMP_MAX = 45
_WARM_LIMIT = 25
_MILD_LIMIT = 15


# {"責務":{"_check_temp":"室温が数値で、指定の範囲に入っているか検査する"},
#  "処理":["真偽値と数値以外を拒否する","有限でない値を拒否する","範囲外なら拒否する"],
#  "引数":{"temp_c":"室温（摂氏）"},
#  "戻り値":{},
#  "エラー":"数値でない、有限でない、範囲外（−10〜45 度）の時は ValueError"}
def _check_temp(temp_c):
    # 真偽値は数値に見えるが、入力の取り違えなので拒否する
    if isinstance(temp_c, bool) or not isinstance(temp_c, (int, float)):
        raise ValueError("室温は数値で指定してください")
    if temp_c != temp_c or temp_c in (float("inf"), float("-inf")):
        raise ValueError("室温は有限の数で指定してください")
    if temp_c < _TEMP_MIN or temp_c > _TEMP_MAX:
        raise ValueError(f"室温は {_TEMP_MIN} 度以上 {_TEMP_MAX} 度以下で指定してください")


# {"責務":{"flower_water_change_days":"室温から切り花の水を替える間隔を日数で決める"},
#  "処理":["室温を検査する","25 度以上なら 1 日を返す","15 度以上なら 2 日を返す","それ未満なら 3 日を返す"],
#  "引数":{"temp_c":"室温（摂氏、−10〜45 度）"},
#  "戻り値":{"日数":"水を替える間隔（整数、日）"},
#  "副作用":{},
#  "エラー":"数値でない、有限でない、範囲外の時は ValueError"}
def flower_water_change_days(temp_c):
    _check_temp(temp_c)

    # 室温が高い区分から順に判定する（境目の温度は上の区分に入る）
    if temp_c >= _WARM_LIMIT:
        return 1
    if temp_c >= _MILD_LIMIT:
        return 2
    return 3


# {"責務":{"flower_water_change_days_display":"日数に単位を付けた日本語の表示文を作る"},
#  "処理":["日数を整数として扱う","「N 日」の形にする"],
#  "引数":{"days":"日数（整数）"},
#  "戻り値":{"表示":"表示文（例: 「2 日」）"},
#  "エラー":"整数でない、負の時は ValueError"}
def flower_water_change_days_display(days):
    if isinstance(days, bool) or not isinstance(days, int) or days < 0:
        raise ValueError("日数は 0 以上の整数で指定してください")
    return f"{days} 日"
