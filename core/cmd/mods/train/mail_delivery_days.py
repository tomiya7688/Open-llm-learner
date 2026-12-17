# 判断: 速達は普通より 1 日短くし、最低 1 日とする（表の値が 1 日の区分でも 0 日にしない）。
# 日数は表で決め、計算の端数は出ない。外部への通信・ファイルI/Oは行わない。
# 区分と種別は日本語の文字列で受け取る。

# 普通郵便の配達日数（区分ごと）
_NORMAL_DAYS = {"同じ県": 1, "隣の県": 2, "遠方": 3}

# 種別の一覧（速達か普通か）
_KINDS = ("普通", "速達")

# 表示に付ける単位
UNIT = "日"


# {"責務":{"mail_delivery_days":"送る先の区分と種別から、配達にかかる日数を表で求める"},
#  "処理":["区分が表にあるかを確かめる","種別が普通か速達かを確かめる","普通の日数を表から取る","速達なら 1 日短くし、最低 1 日にする"],
#  "引数":{"area":"送る先の区分（同じ県・隣の県・遠方）","kind":"種別（普通・速達）"},
#  "戻り値":{"days":"配達の日数（整数、日）"},
#  "エラー":"区分や種別が表にない時は ValueError"}
def mail_delivery_days(area, kind):
    # 文字列かつ表にある区分かを確かめる（文字列以外で表を引かないため先に型を見る）
    if not isinstance(area, str) or area not in _NORMAL_DAYS:
        raise ValueError("区分は 同じ県・隣の県・遠方 のどれかにしてください")

    # 種別は普通か速達だけ受け付ける
    if not isinstance(kind, str) or kind not in _KINDS:
        raise ValueError("種別は 普通・速達 のどれかにしてください")

    # 普通の日数を表から取る
    days = _NORMAL_DAYS[area]

    # 速達は 1 日短く、最低 1 日にする
    if kind == "速達":
        days = max(1, days - 1)
    return days


# {"責務":{"format_days":"配達の日数を表示用の文字列（例: 2日）にする"},
#  "処理":["日数を整数として確かめる","単位を付けて文字列にする"],
#  "引数":{"days":"表示する日数（整数）"},
#  "戻り値":{"text":"表示用の文字列"},
#  "エラー":"整数でない時は ValueError"}
def format_days(days):
    # 整数でない値は表示しない
    if isinstance(days, bool) or not isinstance(days, int):
        raise ValueError("日数は整数で指定してください")
    return str(days) + UNIT
