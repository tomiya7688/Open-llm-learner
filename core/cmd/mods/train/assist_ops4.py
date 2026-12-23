# 補助機能の第十二陣（U3610〜U3617 と額の外寸 U3611）の純粋な関数を、学習の要求の op として呼べるようにする入口。
# {"責務":"読書の一覧・額の外寸・観測の記録・校正の指摘・工程の時間・発注の一覧・売上の期間・注文の一覧の八つの部品を、要求の辞書から呼べる op にまとめる。学習の状態や資源には触れない",
#  "処理":["要求の型を検査する（assist_ops2 の検査の部品を使う）","部品の関数に渡し、結果を JSON にできる dict で返す","部品の ValueError・TypeError は trainer.InputError にして、400 の error として返す"],
#  "引数":{"req":"各 op の要求の辞書（op ごとの形は各 utility_*_op の説明を参照）"},
#  "戻り値":{"各 op":"結果の dict（各 op の戻り値の説明を参照）"},
#  "副作用":{"ファイル":"なし","通信":"なし。利用者の文章や表は引数と戻り値の中だけで扱う"},
#  "エラー":"入力の誤りは trainer.InputError（ValueError の派生）"}
import frame_size
import observation_log
import order_slip
import proof_log
import process_log
import reading_list
import reorder_list
import sales_period
import trainer
from assist_ops2 import _call_checked, _need_list, _need_number, _need_str


# {"責務":{"utility_reading_list_op":"読書の CSV から、重複した書名・書名と著者の一覧・著者ごとの件数を求める（op: utility_reading_list）"},
#  "処理":["text が文字列かを検査する","reading_list.summarize_reading に渡す"],
#  "引数":{"req":"text（CSV の文字列。1 行目は見出しで「書名」「著者」が必要、「読了日」は省略可）"},
#  "戻り値":{"dict":"duplicate_titles、books（重複を除いた {書名, 著者} の列）、by_author（著者ごとの件数）、read_count（読了日のある行の数）"},
#  "副作用":"なし",
#  "エラー":"文字列でない、見出しや行の誤りは trainer.InputError"}
def utility_reading_list_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    text = _need_str(req, "text")
    return _call_checked(reading_list.summarize_reading, text)


# {"責務":{"utility_frame_size_op":"作品と額の寸法から、額の外寸と四辺の材料の本数・切り損失を求める（op: utility_frame_size）"},
#  "処理":["寸法の五つを数として検査し、kerf_mm は省略時 0 とする","frame_size.frame_size に渡す"],
#  "引数":{"req":"work_w_mm・work_h_mm（作品の幅と高さ、mm）、mat_mm（マットの幅）、face_mm（見付けの幅）、bar_mm（材料の長さ）、kerf_mm（切断の刃の幅、省略可）"},
#  "戻り値":{"dict":"outer_w_mm、outer_h_mm、pieces_mm、bars（必要な本数）、cuts、kerf_loss_mm、bar_layout"},
#  "副作用":"なし",
#  "エラー":"寸法が数でない、範囲外、材料より長い辺がある時は trainer.InputError"}
def utility_frame_size_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    work_w = _need_number(req, "work_w_mm")
    work_h = _need_number(req, "work_h_mm")
    mat = _need_number(req, "mat_mm")
    face = _need_number(req, "face_mm")
    bar = _need_number(req, "bar_mm")
    kerf = _need_number(req, "kerf_mm") if "kerf_mm" in req else 0.0
    return _call_checked(frame_size.frame_size, work_w, work_h, mat, face, bar, kerf)


# {"責務":{"utility_observation_log_op":"観測の行から対象ごとの回数と最後の日を求め、未観測の対象を一覧にする（op: utility_observation_log）"},
#  "処理":["rows と targets が列かを検査する","observation_log.observation_summary に渡す"],
#  "引数":{"req":"rows（[日付, 対象名, 天候] の列）、targets（確かめたい対象名の列）"},
#  "戻り値":{"dict":"counts（対象ごとの count と last）、unobserved（観測の無い対象名の列）"},
#  "副作用":"なし",
#  "エラー":"行の形・日付・対象名・天候の誤りは trainer.InputError"}
def utility_observation_log_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    rows = _need_list(req, "rows")
    targets = _need_list(req, "targets")
    return _call_checked(observation_log.observation_summary, rows, targets)


# {"責務":{"utility_proof_log_op":"校正の指摘を行番号順の表にし、未対応の指摘を一覧にする（op: utility_proof_log）"},
#  "処理":["rows が列かを検査する","proof_log.proof_table に渡す"],
#  "引数":{"req":"rows（[行番号, 指摘, 状態] の列）"},
#  "戻り値":{"dict":"table（行番号順の辞書の列）、open（未対応の辞書の列）"},
#  "副作用":"なし",
#  "エラー":"行の形・行番号・状態の誤りは trainer.InputError"}
def utility_proof_log_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    rows = _need_list(req, "rows")
    return _call_checked(proof_log.proof_table, rows)


# {"責務":{"utility_process_log_op":"工程ごとの所要時間を表にし、合計と割合を求める（op: utility_process_log）"},
#  "処理":["rows が列かを検査する","process_log.process_table に渡す"],
#  "引数":{"req":"rows（[工程名, 所要時間（分）] の列）"},
#  "戻り値":{"dict":"table（工程名・minutes・share の列）、total_minutes、total（hours と minutes）"},
#  "副作用":"なし",
#  "エラー":"空の列、工程名や所要時間の誤りは trainer.InputError"}
def utility_process_log_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    rows = _need_list(req, "rows")
    return _call_checked(process_log.process_table, rows)


# {"責務":{"utility_reorder_list_op":"在庫が最低在庫を下回る品目と発注数を一覧にする（op: utility_reorder_list）"},
#  "処理":["rows が列かを検査する","reorder_list.reorder_list に渡し、items の項目にする"],
#  "引数":{"req":"rows（[品目, 在庫数, 最低在庫, 発注の単位] の列）"},
#  "戻り値":{"dict":"items（品目・在庫数・最低在庫・発注の単位・発注数の辞書の列）"},
#  "副作用":"なし",
#  "エラー":"行の形や数の誤りは trainer.InputError"}
def utility_reorder_list_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    rows = _need_list(req, "rows")
    return {"items": _call_checked(reorder_list.reorder_list, rows)}


# {"責務":{"utility_sales_period_op":"売上の行を店ごとに、今の期間と前の期間で集計し、差を求める（op: utility_sales_period）"},
#  "処理":["rows・current・previous が列かを検査する","sales_period.sales_period に渡し、items の項目にする"],
#  "引数":{"req":"rows（[日付, 店, 金額] の列）、current（[開始日, 終了日]）、previous（[開始日, 終了日]）"},
#  "戻り値":{"dict":"items（店・current・previous・diff の辞書の列）"},
#  "副作用":"なし",
#  "エラー":"行の形・日付・期間の順序の誤りは trainer.InputError"}
def utility_sales_period_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    rows = _need_list(req, "rows")
    current = _need_list(req, "current")
    previous = _need_list(req, "previous")
    return {"items": _call_checked(sales_period.sales_period, rows, current, previous)}


# {"責務":{"utility_order_slip_op":"注文の行を日付と品目ごとの合計にし、重複した注文の番号を求める（op: utility_order_slip）"},
#  "処理":["rows が列かを検査する","order_slip.order_slip に渡す"],
#  "引数":{"req":"rows（[注文の番号, 日付, 品目, 数量] の列）"},
#  "戻り値":{"dict":"totals（日付・品目・数量の辞書の列）、duplicate_orders（重複した番号の列）"},
#  "副作用":"なし",
#  "エラー":"行の形・番号・日付・数量の誤りは trainer.InputError"}
def utility_order_slip_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    rows = _need_list(req, "rows")
    return _call_checked(order_slip.order_slip, rows)


# 第十二陣の op の名前と関数の対応。serve_main は OPS の名前を許可リスト（LEARN_OPS）と照らして登録する
OPS = {
    "utility_reading_list": utility_reading_list_op,
    "utility_frame_size": utility_frame_size_op,
    "utility_observation_log": utility_observation_log_op,
    "utility_proof_log": utility_proof_log_op,
    "utility_process_log": utility_process_log_op,
    "utility_reorder_list": utility_reorder_list_op,
    "utility_sales_period": utility_sales_period_op,
    "utility_order_slip": utility_order_slip_op,
}
