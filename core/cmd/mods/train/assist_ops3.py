# 補助機能の第十一陣（U3601〜U3609）の純粋な関数を、学習の要求の op として呼べるようにする入口。
# {"責務":"対局の勝敗・風・出席・期間・曲目・番号・歩留まり・練習・修理の九つの部品を、要求の辞書から呼べる op にまとめる。学習の状態や資源には触れない",
#  "処理":["要求の型を検査する（assist_ops2 の検査の部品を使う）","部品の関数に渡し、結果を JSON にできる dict で返す","部品の ValueError・TypeError は trainer.InputError にして、400 の error として返す"],
#  "引数":{"req":"各 op の要求の辞書（op ごとの形は各 utility_*_op の説明を参照）"},
#  "戻り値":{"各 op":"結果の dict（各 op の戻り値の説明を参照）"},
#  "副作用":{"ファイル":"なし","通信":"なし。利用者の文章や表は引数と戻り値の中だけで扱う"},
#  "エラー":"入力の誤りは trainer.InputError（ValueError の派生）"}
import attendance_tally
import period_span
import repair_log
import serial_numbers
import setlist_tools
import sport_pace
import wind_tools
import win_record
import yield_rate
from assist_ops2 import _call_checked, _need_dict, _need_int, _need_list, _need_number, _need_str


# {"責務":{"utility_win_record_op":"勝敗の列から件数・勝率・最長連勝を求める（op: utility_win_record）"},
#  "処理":["results が列かを検査する","win_record.tally に渡す"],
#  "引数":{"req":"results（\"win\"・\"loss\"・\"draw\" の文字列の列）"},
#  "戻り値":{"dict":"games（件数）、wins、losses、draws、win_rate（％・小数第1位、対象がなければ None）、longest_win_streak（最長連勝）"},
#  "副作用":"なし",
#  "エラー":"型の誤りや知らない語は trainer.InputError"}
def utility_win_record_op(req):
    results = _need_list(req, "results")
    return _call_checked(win_record.tally, results)


# {"責務":{"utility_wind_op":"風向の度数を 16 方位の名前にし、風速を風力階級（ビューフォート）にする（op: utility_wind）"},
#  "処理":["deg と ms が数かを検査する","wind_tools.direction_name と wind_tools.beaufort に渡す"],
#  "引数":{"req":"deg（風向の度数。0 が北で時計回り、0〜360）、ms（風速の m/s、0 以上）"},
#  "戻り値":{"dict":"direction（16 方位の名前）、beaufort（風力階級 0〜12）"},
#  "副作用":"なし",
#  "エラー":"型の誤りや範囲外は trainer.InputError"}
def utility_wind_op(req):
    deg = _need_number(req, "deg")
    ms = _need_number(req, "ms")
    return {
        "direction": _call_checked(wind_tools.direction_name, deg),
        "beaufort": _call_checked(wind_tools.beaufort, ms),
    }


# {"責務":{"utility_attendance_op":"名前から出欠の列への辞書で、出席回数・出席率・回ごとの人数を求める（op: utility_attendance）"},
#  "処理":["records が辞書かを検査する","attendance_tally.tally に渡す"],
#  "引数":{"req":"records（名前から出欠の列（\"o\"・\"x\" または true・false）への辞書）"},
#  "戻り値":{"dict":"sessions（回の数）、participants（名前ごとの attended と rate）、per_session（回ごとの出席人数）"},
#  "副作用":"なし",
#  "エラー":"型の誤りや列の長さの違いは trainer.InputError"}
def utility_attendance_op(req):
    records = _need_dict(req, "records")
    return _call_checked(attendance_tally.tally, records)


# {"責務":{"utility_period_span_op":"開始日と終了日から、日数・年月日の差・和暦の表示文を作る（op: utility_period_span）"},
#  "処理":["start と end が文字列かを検査する","period_span.describe_period に渡す"],
#  "引数":{"req":"start（開始日、YYYY-MM-DD）、end（終了日、YYYY-MM-DD、開始日以降）"},
#  "戻り値":{"dict":"days、years、months、remainder_days、start_wareki、end_wareki、text（表示文）"},
#  "副作用":"なし",
#  "エラー":"日付の形や順序の誤り、和暦にできない日付は trainer.InputError"}
def utility_period_span_op(req):
    start = _need_str(req, "start")
    end = _need_str(req, "end")
    return _call_checked(period_span.describe_period, start, end)


# {"責務":{"utility_setlist_op":"曲目を季節順に並べ、合計時間と重複した曲名を求める（op: utility_setlist）"},
#  "処理":["songs が列かを検査する","setlist_tools.arrange_setlist に渡す"],
#  "引数":{"req":"songs（[曲名, 季節, 分数] の列。季節は春・夏・秋・冬）"},
#  "戻り値":{"dict":"songs（季節順の曲の列）、total_minutes、hours、rest_minutes、text（合計の表示文）、duplicates（重複した曲名）"},
#  "副作用":"なし",
#  "エラー":"曲の形や季節・分数の誤りは trainer.InputError"}
def utility_setlist_op(req):
    songs = _need_list(req, "songs")
    return _call_checked(setlist_tools.arrange_setlist, songs)


# {"責務":{"utility_serial_op":"番号の重複と欠番を調べ、次の空き番号を作る（op: utility_serial）"},
#  "処理":["items が列、width が整数かを検査する","serial_numbers.check_serials で重複と欠番を求める","serial_numbers.next_free で次の空き番号を作る（空の列は部品が拒否する）"],
#  "引数":{"req":"items（番号の文字列の列、例 \"A-0012\"）、width（ゼロ埋めの桁数、1 以上）"},
#  "戻り値":{"dict":"duplicates（重複した番号の列）、gaps（欠番の列）、next（次の空き番号）"},
#  "副作用":"なし",
#  "エラー":"番号の形の誤りや空の列は trainer.InputError"}
def utility_serial_op(req):
    items = _need_list(req, "items")
    width = _need_int(req, "width")
    result = dict(_call_checked(serial_numbers.check_serials, items))
    result["next"] = _call_checked(serial_numbers.next_free, items, width)
    return result


# {"責務":{"utility_yield_op":"投入量と産出量の組から、歩留まり・合計・一日の平均を求める（op: utility_yield）"},
#  "処理":["items が列かを検査する","yield_rate.yield_summary に渡す"],
#  "引数":{"req":"items（[投入量, 産出量] の列。1 行が 1 日）"},
#  "戻り値":{"dict":"yield_percent（歩留まり・％）、total_input、total_output、daily_average"},
#  "副作用":"なし",
#  "エラー":"行の形や数の誤りは trainer.InputError"}
def utility_yield_op(req):
    items = _need_list(req, "items")
    return _call_checked(yield_rate.yield_summary, items)


# {"責務":{"utility_sport_pace_op":"練習の行から、種目別と週別の合計と 100m あたりのペースを求める（op: utility_sport_pace）"},
#  "処理":["rows が列かを検査する","sport_pace.summarize_practice に渡す"],
#  "引数":{"req":"rows（date・event・minutes・meters（省略可）を持つ辞書の列）"},
#  "戻り値":{"dict":"by_event（種目ごとの minutes・meters・pace_min_per_100m）、by_week（\"YYYY-Www\" ごとの minutes・meters）"},
#  "副作用":"なし",
#  "エラー":"行の形や日付・数の誤りは trainer.InputError"}
def utility_sport_pace_op(req):
    rows = _need_list(req, "rows")
    return _call_checked(sport_pace.summarize_practice, rows)


# {"責務":{"utility_repair_log_op":"修理の行から、対象ごとの回数と費用、保証期限の一覧を求める（op: utility_repair_log）"},
#  "処理":["rows が列、as_of が文字列かを検査する","repair_log.summarize_repairs に基準日と一緒に渡す（今日の日付は使わない）"],
#  "引数":{"req":"rows（date・target・content・cost・warranty_until（省略可）を持つ辞書の列）、as_of（基準日、YYYY-MM-DD）"},
#  "戻り値":{"dict":"by_target（対象ごとの count と cost）、warranty（expired・expiring_soon の列）"},
#  "副作用":"なし",
#  "エラー":"行の形・基準日の誤りは trainer.InputError"}
def utility_repair_log_op(req):
    rows = _need_list(req, "rows")
    as_of = _need_str(req, "as_of")
    return _call_checked(repair_log.summarize_repairs, rows, as_of)


# 第十一陣の op の名前と関数の対応。serve_main は OPS の名前を許可リスト（LEARN_OPS）と照らして登録する
OPS = {
    "utility_win_record": utility_win_record_op,
    "utility_wind": utility_wind_op,
    "utility_attendance": utility_attendance_op,
    "utility_period_span": utility_period_span_op,
    "utility_setlist": utility_setlist_op,
    "utility_serial": utility_serial_op,
    "utility_yield": utility_yield_op,
    "utility_sport_pace": utility_sport_pace_op,
    "utility_repair_log": utility_repair_log_op,
}
