# 補助機能の第十一陣（U3601〜U3609）の純粋な関数を、学習の要求の op として呼べるようにする入口。
# {"責務":"対局の勝敗・風・出席・期間・曲目・番号・歩留まり・練習・修理の九つの部品を、要求の辞書から呼べる op にまとめる。学習の状態や資源には触れない",
#  "処理":["要求の型を検査する（assist_ops2 の検査の部品を使う）","部品の関数に渡し、結果を JSON にできる dict で返す","部品の ValueError・TypeError は trainer.InputError にして、400 の error として返す"],
#  "引数":{"req":"各 op の要求の辞書（op ごとの形は各 utility_*_op の説明を参照）"},
#  "戻り値":{"各 op":"結果の dict（各 op の戻り値の説明を参照）"},
#  "副作用":{"ファイル":"なし","通信":"なし。利用者の文章や表は引数と戻り値の中だけで扱う"},
#  "エラー":"入力の誤りは trainer.InputError（ValueError の派生）"}
import attendance_tally
import lr_search
import model_card_md
import ollama_modelfile
import period_span
import repair_log
import serial_numbers
import setlist_tools
import sport_pace
import trainer
import training_checks
import wind_tools
import win_record
import yield_rate
from assist_ops2 import _call_checked, _need_dict, _need_int, _need_list, _need_number, _need_str

# 学習画面の既定の最大長の比率（training_checks.stability_report の既定と同じ値）
_STABILITY_DEFAULT_RATIO = 3.0


# {"責務":{"utility_win_record_op":"勝敗の列から件数・勝率・最長連勝を求める（op: utility_win_record）"},
#  "処理":["results が列かを検査する","win_record.tally に渡す"],
#  "引数":{"req":"results（\"win\"・\"loss\"・\"draw\" の文字列の列）"},
#  "戻り値":{"dict":"games（件数）、wins、losses、draws、win_rate（％・小数第1位、対象がなければ None）、longest_win_streak（最長連勝）"},
#  "副作用":"なし",
#  "エラー":"型の誤りや知らない語は trainer.InputError"}
def utility_win_record_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    results = _need_list(req, "results")
    return _call_checked(win_record.tally, results)


# {"責務":{"utility_wind_op":"風向の度数を 16 方位の名前にし、風速を風力階級（ビューフォート）にする（op: utility_wind）"},
#  "処理":["deg と ms が数かを検査する","wind_tools.direction_name と wind_tools.beaufort に渡す"],
#  "引数":{"req":"deg（風向の度数。0 が北で時計回り、0〜360）、ms（風速の m/s、0 以上）"},
#  "戻り値":{"dict":"direction（16 方位の名前）、beaufort（風力階級 0〜12）"},
#  "副作用":"なし",
#  "エラー":"型の誤りや範囲外は trainer.InputError"}
def utility_wind_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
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
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    records = _need_dict(req, "records")
    return _call_checked(attendance_tally.tally, records)


# {"責務":{"utility_period_span_op":"開始日と終了日から、日数・年月日の差・和暦の表示文を作る（op: utility_period_span）"},
#  "処理":["start と end が文字列かを検査する","period_span.describe_period に渡す"],
#  "引数":{"req":"start（開始日、YYYY-MM-DD）、end（終了日、YYYY-MM-DD、開始日以降）"},
#  "戻り値":{"dict":"days、years、months、remainder_days、start_wareki、end_wareki、text（表示文）"},
#  "副作用":"なし",
#  "エラー":"日付の形や順序の誤り、和暦にできない日付は trainer.InputError"}
def utility_period_span_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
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
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    songs = _need_list(req, "songs")
    return _call_checked(setlist_tools.arrange_setlist, songs)


# {"責務":{"utility_serial_op":"番号の重複と欠番を調べ、次の空き番号を作る（op: utility_serial）"},
#  "処理":["items が列、width が整数かを検査する","serial_numbers.check_serials で重複と欠番を求める","serial_numbers.next_free で次の空き番号を作る（空の列は部品が拒否する）"],
#  "引数":{"req":"items（番号の文字列の列、例 \"A-0012\"）、width（ゼロ埋めの桁数、1 以上）"},
#  "戻り値":{"dict":"duplicates（重複した番号の列）、gaps（欠番の列）、next（次の空き番号）"},
#  "副作用":"なし",
#  "エラー":"番号の形の誤りや空の列は trainer.InputError"}
def utility_serial_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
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
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    items = _need_list(req, "items")
    return _call_checked(yield_rate.yield_summary, items)


# {"責務":{"utility_sport_pace_op":"練習の行から、種目別と週別の合計と 100m あたりのペースを求める（op: utility_sport_pace）"},
#  "処理":["rows が列かを検査する","sport_pace.summarize_practice に渡す"],
#  "引数":{"req":"rows（date・event・minutes・meters（省略可）を持つ辞書の列）"},
#  "戻り値":{"dict":"by_event（種目ごとの minutes・meters・pace_min_per_100m）、by_week（\"YYYY-Www\" ごとの minutes・meters）"},
#  "副作用":"なし",
#  "エラー":"行の形や日付・数の誤りは trainer.InputError"}
def utility_sport_pace_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    rows = _need_list(req, "rows")
    return _call_checked(sport_pace.summarize_practice, rows)


# {"責務":{"utility_repair_log_op":"修理の行から、対象ごとの回数と費用、保証期限の一覧を求める（op: utility_repair_log）"},
#  "処理":["rows が列、as_of が文字列かを検査する","repair_log.summarize_repairs に基準日と一緒に渡す（今日の日付は使わない）"],
#  "引数":{"req":"rows（date・target・content・cost・warranty_until（省略可）を持つ辞書の列）、as_of（基準日、YYYY-MM-DD）"},
#  "戻り値":{"dict":"by_target（対象ごとの count と cost）、warranty（expired・expiring_soon の列）"},
#  "副作用":"なし",
#  "エラー":"行の形・基準日の誤りは trainer.InputError"}
def utility_repair_log_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    rows = _need_list(req, "rows")
    as_of = _need_str(req, "as_of")
    return _call_checked(repair_log.summarize_repairs, rows, as_of)


# {"責務":{"utility_modelfile_op":"GGUF のパスと任意の SYSTEM・パラメータから、Ollama 向け Modelfile の文面を作る（op: utility_modelfile）"},
#  "処理":["gguf_path が str かを検査する","system_prompt と parameters は有る時だけ渡す","ollama_modelfile.modelfile_text に渡す"],
#  "引数":{"req":"gguf_path（GGUF のパス）、system_prompt（任意の SYSTEM の文）、parameters（任意のパラメータの dict）"},
#  "戻り値":{"dict":"text（Modelfile の文面。末尾に改行あり）"},
#  "副作用":"なし（Ollama の起動やファイルの書込みはしない）",
#  "エラー":"パスの誤り・パラメータの名前や値の誤りは trainer.InputError"}
def utility_modelfile_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    gguf_path = _need_str(req, "gguf_path")
    system_prompt = req.get("system_prompt")
    parameters = req.get("parameters")
    text = _call_checked(ollama_modelfile.modelfile_text, gguf_path, system_prompt, parameters)
    return {"text": text}


# {"責務":{"utility_model_card_md_op":"学習したモデルの項目の辞書から、モデルカードの Markdown を作る（op: utility_model_card_md）"},
#  "処理":["info が dict かを検査する","model_card_md.model_card_md に渡す"],
#  "引数":{"req":"info（name・base_model・purpose・data_summary・limits を持つ、値が空でない文字列の dict）"},
#  "戻り値":{"dict":"markdown（モデルカードの Markdown。末尾に改行あり）"},
#  "副作用":"なし",
#  "エラー":"info が dict でない、項目が無い・空の時は trainer.InputError"}
def utility_model_card_md_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    info = _need_dict(req, "info")
    return {"markdown": _call_checked(model_card_md.model_card_md, info)}


# {"責務":{"_score_table":"要求の点数の辞書（キーは学習率の文字列）を、学習率の実数をキーにした辞書に直す"},
#  "処理":["各キーを float にする（読めなければ ValueError）","有限な実数でないキーは拒否する"],
#  "引数":{"scores":"学習率の文字列をキー、点数を値にした dict"},
#  "戻り値":{"table":"学習率（float）をキー、点数を値にした dict"},
#  "副作用":{"対象":"なし"},
#  "エラー":{"ValueError":"キーが数として読めない、または有限でない時"}}
def _score_table(scores):
    table = {}
    for key, value in scores.items():
        try:
            lr = float(key)
        except (TypeError, ValueError):
            raise ValueError(f"scores のキー {key!r} は学習率の数にしてください")
        # 無限大や NaN の学習率は候補にならないので拒否する
        if lr != lr or lr in (float("inf"), float("-inf")):
            raise ValueError(f"scores のキー {key!r} は有限な数にしてください")
        table[lr] = value
    return table


# {"責務":{"utility_lr_pick_op":"学習率の候補と、学習率ごとの点数の表から、点数が最も小さい学習率を選ぶ（op: utility_lr_pick）"},
#  "処理":["candidates が列、scores が dict かを検査する","scores を学習率の実数の表にする（_score_table）","表を引く評価関数を作り、lr_search.pick_lr に渡す（表に無い候補は ValueError）"],
#  "引数":{"req":"candidates（学習率の数の列。最大 8 件）、scores（学習率の文字列をキー、点数を値にした dict）"},
#  "戻り値":{"dict":"best_lr（最良の学習率）、scores（str(学習率) をキーにした点数の dict）"},
#  "副作用":"なし（評価は要求の表を引くだけで、学習はしない）",
#  "エラー":"候補の誤り・表に無い候補・点数の誤りは trainer.InputError"}
def utility_lr_pick_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    candidates = _need_list(req, "candidates")
    table = _score_table(_need_dict(req, "scores"))

    # 表に無い学習率は点数が決まらないので拒否する
    def evaluate(lr):
        if lr not in table:
            raise ValueError(f"学習率 {lr} の点数が scores にありません")
        return table[lr]

    return _call_checked(lr_search.pick_lr, candidates, evaluate)


# {"責務":{"utility_stability_op":"同じ prompt の出力の一覧から、空の出力の数・長さの最大と最小・安定かどうかを求める（op: utility_stability）"},
#  "処理":["outputs が列かを検査する","max_len_ratio が有れば数かを検査し、無ければ既定の 3.0 を使う","training_checks.stability_report に渡す"],
#  "引数":{"req":"outputs（出力の文字列の列）、max_len_ratio（任意。最大長が最小長の何倍まで許すか、正の数）"},
#  "戻り値":{"dict":"empty（空の数）、max_len、min_len（文字数）、ok（安定なら真）"},
#  "副作用":"なし",
#  "エラー":"出力が列でない・空・文字列でない、比率が正の数でない時は trainer.InputError"}
def utility_stability_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    outputs = _need_list(req, "outputs")
    ratio = _need_number(req, "max_len_ratio") if "max_len_ratio" in req else _STABILITY_DEFAULT_RATIO
    return _call_checked(training_checks.stability_report, outputs, ratio)


# 第十一陣の op の名前と関数の対応。serve_main は OPS の名前を許可リスト（LEARN_OPS）と照らして登録する
OPS = {
    "utility_modelfile": utility_modelfile_op,
    "utility_model_card_md": utility_model_card_md_op,
    "utility_lr_pick": utility_lr_pick_op,
    "utility_stability": utility_stability_op,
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
