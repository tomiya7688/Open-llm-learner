# 補足説明（注記）の挿入位置の純粋な関数（annotation_position.pick_annotation_positions）を、学習の要求の op として呼べるようにする入口（W10）。
# 学習の状態や資源には触れず、結果は JSON にできる値で返す。
# {"責務":"注記の挿入位置の部品を、要求の辞書から呼べる op にまとめる。学習の状態には触れない",
#  "処理":["要求の項目を検査する（assist_ops2 の検査の部品を使う）","部品の関数に渡し、結果を返す","部品の ValueError・TypeError は trainer.InputError にして、400 の error として返す"],
#  "引数":{"req":"op の要求の辞書（utility_annotation_position の形は下の関数の説明を参照）"},
#  "戻り値":{"utility_annotation_position":"items（term と position の辞書の列）"},
#  "副作用":{"ファイル":"なし","通信":"なし。利用者の文章は引数と戻り値の中だけで扱う"},
#  "エラー":"入力の誤りは trainer.InputError（ValueError の派生）"}
import annotation_position
import pair_stats
import trainer
from assist_ops2 import _call_checked, _need_list, _need_str


# {"責務":{"utility_annotation_position_op":"本文と注記の対象の語の一覧から、補足説明の挿入位置を求める（op: utility_annotation_position）"},
#  "処理":["text が文字列、terms が列かを検査する","annotation_position.pick_annotation_positions に渡し、items の項目にする"],
#  "引数":{"req":"text（注記を入れる本文の文字列）、terms（注記の対象の語の文字列の列。空文字列は不可）"},
#  "戻り値":{"dict":"items（term と position の辞書の列。position は語の終わりの直後の 0 始まりの位置で昇順）"},
#  "副作用":"なし",
#  "エラー":"text が文字列でない、terms が列でない、語が文字列でない・空文字列の場合は trainer.InputError"}
def utility_annotation_position_op(req):
    # 型を先に確かめ、部品の検査へ渡す
    text = _need_str(req, "text")
    terms = _need_list(req, "terms")
    return {"items": _call_checked(annotation_position.pick_annotation_positions, text, terms)}


# {"責務":{"utility_pair_stats_op":"対訳の組の列から、件数・平均の長さ・空の組の件数を求める（op: utility_pair_stats）"},
#  "処理":["pairs が列かを検査する","pair_stats.pair_stats に渡し、結果の辞書をそのまま返す"],
#  "引数":{"req":"pairs（(原文, 訳文) の 2 要素の列。空の列も可）"},
#  "戻り値":{"dict":"count・avg_src_len・avg_tgt_len・empty_count の辞書（pair_stats の戻り値と同じ）"},
#  "副作用":"なし",
#  "エラー":"pairs が列でない、組の形や要素の型が誤っている場合は trainer.InputError"}
def utility_pair_stats_op(req):
    # 列の型を先に確かめ、部品の検査へ渡す
    pairs = _need_list(req, "pairs")
    return _call_checked(pair_stats.pair_stats, pairs)


# 第十四陣（W10）の op の名前と関数の対応。serve_main は OPS の名前を許可リスト（LEARN_OPS）と照らして登録する
# 対訳の統計の op（utility_pair_stats）も同じ OPS に並べる。許可リストへの追加は配線の単位で行う
OPS = {
    "utility_annotation_position": utility_annotation_position_op,
    "utility_pair_stats": utility_pair_stats_op,
}
