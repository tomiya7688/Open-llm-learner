# 練習の連続日数（U4211）。練習した日付の一覧と今日の日付から、今日までの連続日数を数える。
# 日付は YYYY-MM-DD の文字列で受け取り、今日の日付も引数で渡す（関数の中で現在の日付を取らない）。
# 今日の練習が無ければ 0 を返す（昨日までの連続を補って数えない）。
# 標準ライブラリだけを使い、外部へ通信しない。
# {"責務":{"module":"練習日の一覧から今日までの連続日数を数える"},
#  "処理":["_parse_date: YYYY-MM-DD の文字列を検査して日付にする","practice_streak: 練習日を重複なく集め、今日から一日ずつ遡って連続を数える"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import datetime
import re

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


# {"責務":{"_parse_date":"YYYY-MM-DD の文字列を日付にする"},
#  "処理":["文字列でない・形式が違う場合を拒否する","存在しない日付を拒否する","datetime.date にして返す"],
#  "引数":{"value":"検査する文字列","name":"エラー文に出す項目名"},
#  "戻り値":"datetime.date",
#  "エラー":{"ValueError":"文字列でない・形式が違う・存在しない日付の場合"}}
def _parse_date(value, name):
    # 文字列以外（数・None など）は日付として扱わない
    if not isinstance(value, str) or not _DATE_RE.match(value):
        raise ValueError(f"{name} は YYYY-MM-DD の文字列で指定してください")
    try:
        return datetime.datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError as exc:
        # 2月30日のような存在しない日付もここで拒否する
        raise ValueError(f"{name} は存在する日付で指定してください") from exc


# {"責務":{"practice_streak":"練習した日付の一覧から、今日までの連続日数を返す"},
#  "処理":["today を日付にする","dates を一つずつ検査し、重複を除く","未来の日付を拒否する","今日から一日ずつ遡り、練習日が続く間数える"],
#  "引数":{"dates":"練習した日付（YYYY-MM-DD）の一覧","today":"今日の日付（YYYY-MM-DD）"},
#  "戻り値":"今日までの連続日数（整数。今日の練習が無ければ 0）",
#  "エラー":{"ValueError":"dates が一覧でない、日付の形式が違う、未来の日付を含む場合"}}
def practice_streak(dates, today):
    # 引数の型を先に確かめる
    if not isinstance(dates, (list, tuple)):
        raise ValueError("dates は一覧で指定してください")
    today_date = _parse_date(today, "today")

    # 同じ日の重複を除き、未来の日付は拒否する
    practiced = set()
    for item in dates:
        day = _parse_date(item, "dates の要素")
        if day > today_date:
            raise ValueError("今日より後の日付は指定できません")
        practiced.add(day)

    # 今日から一日ずつ遡り、練習日が途切れたところで止める
    count = 0
    cursor = today_date
    while cursor in practiced:
        count += 1
        cursor -= datetime.timedelta(days=1)
    return count
