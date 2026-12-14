# 学習環境の保守作業の期限を管理する共通関数（U2306）。
# {"責務":{"module":"最終実施日と周期から次回期限を求め、残り日数で超過・間近・余裕に分け、表示用の日本語一覧を作る（標準ライブラリの datetime のみ使用）"},
#  "処理":["日付は YYYY-MM-DD の文字列だけを受け付ける","周期は 1 以上の整数だけを受け付ける","期限と残り日数は日単位で計算する"],
#  "引数":{},"戻り値":{},"副作用":{},"エラー":{"ValueError":"日付形式の誤り、周期が 1 未満、空の項目一覧、項目の欠落や型の誤り"}}
import datetime
import re


# 日付文字列の形式（YYYY-MM-DD、桁数固定）を表す正規表現。
_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# 「間近」と判定する残り日数の上限（この日数以内なら soon に分類する）。
SOON_DAYS = 7


# {"責務":{"_parse_date":"YYYY-MM-DD 形式の文字列を datetime.date に変換する"},
#  "処理":["文字列型かつ正規表現に一致するかを確かめる","datetime.strptime で実在する日付かを確かめる"],
#  "引数":{"value":"判定する値","label":"エラーメッセージに出す項目名"},
#  "戻り値":{"型":"datetime.date","内容":"変換した日付"},
#  "副作用":{},"エラー":{"ValueError":"文字列でない、形式が違う、実在しない日付の場合"}}
def _parse_date(value, label):
    # 文字列以外や形式違いは、実在性を確かめる前に弾く
    if not isinstance(value, str) or not _DATE_PATTERN.match(value):
        raise ValueError(f"{label} は YYYY-MM-DD 形式の文字列で指定してください: {value!r}")
    try:
        return datetime.datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError(f"{label} が実在する日付ではありません: {value!r}") from exc


# {"責務":{"_check_interval":"周期が 1 以上の整数であることを確かめる"},
#  "処理":["bool は整数として扱わない","1 未満は拒否する"],
#  "引数":{"interval_days":"判定する周期（日数）"},
#  "戻り値":{"型":"なし"},
#  "副作用":{},"エラー":{"ValueError":"整数でない、または 1 未満の場合"}}
def _check_interval(interval_days):
    # bool は int の派生型なので、真偽値は周期として扱わない
    if isinstance(interval_days, bool) or not isinstance(interval_days, int):
        raise ValueError(f"周期は整数で指定してください: {interval_days!r}")
    if interval_days < 1:
        raise ValueError(f"周期は 1 以上で指定してください: {interval_days!r}")


# {"責務":{"next_due":"最終実施日と周期から次回期限日を求める"},
#  "処理":["最終実施日を日付に変換する","周期日数を加算して期限日を求める","YYYY-MM-DD 形式の文字列で返す"],
#  "引数":{"last_done":"最終実施日（YYYY-MM-DD）","interval_days":"周期（日数、1 以上の整数）"},
#  "戻り値":{"型":"str","内容":"次回期限日（YYYY-MM-DD）"},
#  "副作用":{},"エラー":{"ValueError":"日付形式の誤り、周期が 1 未満、または整数でない場合"}}
def next_due(last_done, interval_days):
    done = _parse_date(last_done, "最終実施日")
    _check_interval(interval_days)
    return (done + datetime.timedelta(days=interval_days)).strftime("%Y-%m-%d")


# {"責務":{"days_left":"今日から期限までの残り日数を求める"},
#  "処理":["今日と期限を日付に変換する","期限から今日を引いて日数を返す"],
#  "引数":{"today":"今日の日付（YYYY-MM-DD）","due":"期限日（YYYY-MM-DD）"},
#  "戻り値":{"型":"int","内容":"残り日数（0 は今日が期限、負の値は超過日数の逆符号）"},
#  "副作用":{},"エラー":{"ValueError":"日付形式の誤りの場合"}}
def days_left(today, due):
    today_date = _parse_date(today, "今日")
    due_date = _parse_date(due, "期限日")
    return (due_date - today_date).days


# {"責務":{"_validate_item":"点検項目 1 件の形式を確かめ、名前・最終実施日・周期を取り出す"},
#  "処理":["項目が dict で必要なキーを持つかを確かめる","名前は空でない文字列にする","最終実施日と周期を検証する"],
#  "引数":{"item":"点検項目（name, last_done, interval_days を持つ dict）"},
#  "戻り値":{"型":"tuple","内容":"(name, last_done, interval_days)"},
#  "副作用":{},"エラー":{"ValueError":"項目が dict でない、キーが不足する、名前が空、日付や周期が不正な場合"}}
def _validate_item(item):
    if not isinstance(item, dict):
        raise ValueError(f"点検項目は dict で指定してください: {item!r}")
    for key in ("name", "last_done", "interval_days"):
        if key not in item:
            raise ValueError(f"点検項目に {key} がありません: {item!r}")
    name = item["name"]
    if not isinstance(name, str) or not name.strip():
        raise ValueError(f"点検項目の name は空でない文字列で指定してください: {name!r}")
    _parse_date(item["last_done"], "最終実施日")
    _check_interval(item["interval_days"])
    return name, item["last_done"], item["interval_days"]


# {"責務":{"check_schedule":"点検項目の一覧について次回期限と残り日数を求め、超過・間近・余裕に分けた一覧と表示用文字列を作る"},
#  "処理":["一覧が空でないことと今日の日付形式を確かめる","各項目の次回期限と残り日数を求める","残り日数が負なら overdue、0〜7 日なら soon、それ以外は ok に分ける","日本語の複数行の表示文字列を作る"],
#  "引数":{"items":"[{\"name\": str, \"last_done\": \"YYYY-MM-DD\", \"interval_days\": int}] のリスト","today":"今日の日付（YYYY-MM-DD）"},
#  "戻り値":{"型":"dict","内容":{"overdue":"超過した項目の一覧","soon":"7 日以内に期限が来る項目の一覧","ok":"余裕のある項目の一覧","display":"日本語の複数行の表示文字列"},"項目の形式":{"name":"項目名","due":"次回期限日（YYYY-MM-DD）","days_left":"残り日数"}},
#  "副作用":{},"エラー":{"ValueError":"items が空または list でない、項目の形式や日付・周期が不正、today の形式が不正な場合"}}
def check_schedule(items, today):
    if not isinstance(items, list) or not items:
        raise ValueError("点検項目は 1 件以上のリストで指定してください")
    _parse_date(today, "今日")

    overdue, soon, ok = [], [], []
    for item in items:
        name, last_done, interval_days = _validate_item(item)
        due = next_due(last_done, interval_days)
        left = days_left(today, due)
        entry = {"name": name, "due": due, "days_left": left}
        # 超過は負、間近は 0〜SOON_DAYS 日、それ以外は余裕として分類する
        if left < 0:
            overdue.append(entry)
        elif left <= SOON_DAYS:
            soon.append(entry)
        else:
            ok.append(entry)

    return {
        "overdue": overdue,
        "soon": soon,
        "ok": ok,
        "display": _format_display(today, overdue, soon, ok),
    }


# {"責務":{"_format_display":"分類済みの点検結果を日本語の複数行の文字列にする"},
#  "処理":["今日の日付と各区分の件数を先頭に書く","超過・間近・余裕の順に項目を 1 行ずつ書く"],
#  "引数":{"today":"今日の日付（YYYY-MM-DD）","overdue":"超過の項目一覧","soon":"間近の項目一覧","ok":"余裕の項目一覧"},
#  "戻り値":{"型":"str","内容":"複数行の表示文字列"},
#  "副作用":{},"エラー":{}}
def _format_display(today, overdue, soon, ok):
    lines = [
        f"保守作業の点検（基準日 {today}）",
        f"超過: {len(overdue)} 件 / 7日以内: {len(soon)} 件 / 余裕: {len(ok)} 件",
    ]
    # 区分ごとに見出しを付け、項目を 1 行ずつ並べる
    for title, group in (("【超過】", overdue), ("【7日以内】", soon), ("【余裕】", ok)):
        if not group:
            continue
        lines.append(title)
        for entry in group:
            lines.append(_format_line(entry))
    return "\n".join(lines)


# {"責務":{"_format_line":"点検項目 1 件を日本語の 1 行の文字列にする"},
#  "処理":["期限日と残り日数を含める","残り日数が負なら超過日数、0 なら今日が期限と書く"],
#  "引数":{"entry":"項目の dict（name, due, days_left）"},
#  "戻り値":{"型":"str","内容":"1 行の表示文字列"},
#  "副作用":{},"エラー":{}}
def _format_line(entry):
    left = entry["days_left"]
    # 残り日数の表現を三つの場合に分ける
    if left < 0:
        status = f"{-left}日超過"
    elif left == 0:
        status = "今日が期限"
    else:
        status = f"あと{left}日"
    return f"  - {entry['name']}: 期限 {entry['due']}（{status}）"
