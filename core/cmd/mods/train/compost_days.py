# 生ごみの堆肥の期間（U5424）。室温から、堆肥ができるまでの日数を求める。
# 外部への通信・ファイルの読み書きは行わない。
# 判断: 室温は int または float（bool を除く）を受け付け、−10 以上 45 以下の範囲外と NaN は拒否する。

# {"責務":{"compost_days":"室温（摂氏）から、堆肥ができるまでの日数を求める"},
#  "処理":["室温が数値で −10 以上 45 以下かを確かめる","25 度以上なら 30 日、15 度以上なら 45 日、それ未満なら 60 日とする","単位（日）と表示の文を添える"],
#  "引数":{"temperature":"室温（摂氏、−10〜45）"},
#  "戻り値":{"days":"堆肥ができるまでの日数（日）","unit":"単位（日）","text":"表示の文"},
#  "エラー":"室温が数値でない、または範囲外の時は ValueError"}
def compost_days(temperature):
    if isinstance(temperature, bool) or not isinstance(temperature, (int, float)):
        raise ValueError("室温は数値（摂氏）で指定してください")
    if not (-10 <= temperature <= 45):
        raise ValueError("室温は −10 以上 45 以下の摂氏で指定してください")
    # 室温の高い順に日数を決める
    if temperature >= 25:
        days = 30
    elif temperature >= 15:
        days = 45
    else:
        days = 60
    return {"days": days, "unit": "日", "text": f"堆肥ができるまで {days} 日です"}
