# 祭礼の日程表（U4218）。年と行事（月・日・行事名）の一覧から、日付順の日程表の行を作る。
# 曜日は月曜始まりの一字（月火水木金土日）で付ける。年と月日は実在する日に限る。
# 外部接続や保存は行わず、引数だけで計算する。
# {"責務":{"module":"行事の日付を検査し、日付順の日程表と曜日を作る"},
#  "処理":["_check_year: 年が 1〜9999 の整数か検査する","_check_event: 行事の（月, 日, 行事名）を検査し、実在する日付にする","festival_days: 行事を日付順に並べ、曜日を付けた行を返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","ネットワーク":"なし"}}
import datetime


# 曜日の一字。datetime.date.weekday() の 0（月曜）から順に並べる
WEEKDAY_NAMES = "月火水木金土日"


# {"責務":{"_check_year":"年が 1〜9999 の整数かを検査する"},
#  "処理":["bool を拒否する","int 以外を拒否する","1〜9999 の外を拒否する"],
#  "引数":{"year":"検査する年"},
#  "戻り値":"検査済みの年（int）",
#  "エラー":{"ValueError":"整数でない・bool・範囲外の場合"}}
def _check_year(year):
    # bool は int の一種だが、年としては意味がないので拒否する
    if isinstance(year, bool) or not isinstance(year, int):
        raise ValueError("年は整数で指定してください")
    # datetime が扱える範囲に限る
    if year < 1 or year > 9999:
        raise ValueError("年は 1 以上 9999 以下で指定してください")
    return year


# {"責務":{"_check_event":"行事の（月, 日, 行事名）を検査し、その年の日付にする"},
#  "処理":["長さ3の列か確かめる","月と日が整数か確かめる","行事名が空でない文字列か確かめる","datetime.date で実在する日付にする"],
#  "引数":{"event":"（月, 日, 行事名）の列","year":"日付を作る年","index":"エラー文に出す行番号"},
#  "戻り値":"(日付, 行事名) の組。日付は datetime.date",
#  "エラー":{"ValueError":"形が不正・月日が不正・実在しない日の場合"}}
def _check_event(event, year, index):
    if not isinstance(event, (list, tuple)) or len(event) != 3:
        raise ValueError(f"{index} 件目は（月, 日, 行事名）の3要素で指定してください")
    month, day, name = event
    for label, v in (("月", month), ("日", day)):
        if isinstance(v, bool) or not isinstance(v, int):
            raise ValueError(f"{index} 件目の{label}は整数で指定してください")
    if not isinstance(name, str) or name == "":
        raise ValueError(f"{index} 件目の行事名は空でない文字列で指定してください")
    try:
        # 存在しない日（2月30日など）はここで ValueError になる
        d = datetime.date(year, month, day)
    except ValueError:
        raise ValueError(f"{index} 件目の日付が正しくありません: {month}月{day}日")
    return d, name


# {"責務":{"festival_days":"行事の一覧から日付順の日程表の行を作る"},
#  "処理":["年を検査する","各行事を検査して日付にする","日付順（同じ日は入力順）に並べる","日付・曜日・行事名の辞書の列にする"],
#  "引数":{"year":"日程表の年","events":"（月, 日, 行事名）の列"},
#  "戻り値":{"result":"[{date: YYYY-MM-DD, weekday: 一字の曜日, name: 行事名}] の列（日付順）"},
#  "エラー":{"ValueError":"年・行事の一覧・各行事が不正な場合"}}
def festival_days(year, events):
    _check_year(year)
    if not isinstance(events, (list, tuple)):
        raise ValueError("events は列で指定してください")
    dated = []
    for i, event in enumerate(events, start=1):
        dated.append(_check_event(event, year, i))
    # sorted は安定なので、同じ日の行事は入力の順を保つ
    dated.sort(key=lambda pair: pair[0])
    return [
        {
            "date": d.isoformat(),
            "weekday": WEEKDAY_NAMES[d.weekday()],
            "name": name,
        }
        for d, name in dated
    ]
