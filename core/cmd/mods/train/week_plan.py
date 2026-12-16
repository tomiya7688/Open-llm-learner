#!/usr/bin/env python3
# 予定を曜日ごとに並べる純粋な計算。外部接続・ファイル入出力は行わない。
# {"責務":{"week_plan":"予定の名前と曜日の組を、月曜から日曜の順に曜日ごとに並べる"},
#  "処理":["曜日の表記を一覧と照合する","入力の予定を一つずつ曜日の箱に入れる","月曜から日曜の順に箱を並べて返す"],
#  "引数":[],"戻り値":[],"副作用":{}}

# 曜日の表記。この順に並べて返す
WEEKDAYS = ("月", "火", "水", "木", "金", "土", "日")


# {"責務":{"_check_item":"予定の一件が、名前と正しい曜日の組であることを検査する"},"処理":["名前が空でない文字列か確かめる","曜日が月〜日の表記か確かめる"],"引数":{"item":"（名前, 曜日）の組"},"戻り値":{"なし":"検査に通れば何も返さない"},"エラー":{"ValueError":"組でない、名前が空、または曜日の表記が違う時"},"補足":["曜日の表記を推測して直さず、拒否する"]}
def _check_item(item):
    # 名前と曜日の二つの要素を持つ組かを確かめる
    if not isinstance(item, tuple) or len(item) != 2:
        raise ValueError("予定は（名前, 曜日）の組で指定してください")
    name, weekday = item
    # 名前は空でない文字列にする
    if not isinstance(name, str) or name == "":
        raise ValueError("予定の名前は空でない文字列で指定してください")
    # 曜日は月〜日の一字だけを受け付ける
    if weekday not in WEEKDAYS:
        raise ValueError(f"曜日は月〜日の一字で指定してください: {weekday!r}")


# {"責務":{"plan_by_weekday":"予定の一覧を曜日ごとに分け、月曜から日曜の順に並べて返す"},"処理":["予定の一覧を検査する","曜日ごとの空の箱を月曜から日曜の順に用意する","予定を入力の順に該当する曜日の箱へ入れる","箱を曜日の順に並べて返す"],"引数":{"items":"（名前, 曜日）の組の一覧"},"戻り値":{"plan":"（曜日, 予定の名前の一覧）の組を月曜から日曜の順に並べた一覧。予定が無い日は空の一覧"},"副作用":{},"エラー":{"ValueError":"items が一覧でない、または個々の予定が不正な時"},"補足":["同じ曜日の予定は入力の順を保つ","予定が無い曜日も七件に含める"]}
def plan_by_weekday(items):
    # 入力が一覧であることを先に確かめる
    if not isinstance(items, list):
        raise ValueError("items は一覧で指定してください")
    # 全ての予定を検査してから並べる
    for item in items:
        _check_item(item)
    # 曜日ごとの空の箱を、月曜から日曜の順に用意する
    buckets = {weekday: [] for weekday in WEEKDAYS}
    # 入力の順に、該当する曜日の箱へ名前を入れる
    for name, weekday in items:
        buckets[weekday].append(name)
    # 箱を月曜から日曜の順に並べて返す
    return [(weekday, buckets[weekday]) for weekday in WEEKDAYS]
