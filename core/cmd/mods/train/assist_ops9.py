# 補足説明（注記）の挿入位置の純粋な関数（annotation_position.pick_annotation_positions）を、学習の要求の op として呼べるようにする入口（W10）。
# 学習の状態や資源には触れず、結果は JSON にできる値で返す。
# {"責務":"注記の挿入位置の部品を、要求の辞書から呼べる op にまとめる。学習の状態には触れない",
#  "処理":["要求の項目を検査する（assist_ops2 の検査の部品を使う）","部品の関数に渡し、結果を返す","部品の ValueError・TypeError は trainer.InputError にして、400 の error として返す"],
#  "引数":{"req":"op の要求の辞書（utility_annotation_position の形は下の関数の説明を参照）"},
#  "戻り値":{"utility_annotation_position":"items（term と position の辞書の列）"},
#  "副作用":{"ファイル":"なし","通信":"なし。利用者の文章は引数と戻り値の中だけで扱う"},
#  "エラー":"入力の誤りは trainer.InputError（ValueError の派生）"}
import annotation_position
import image_prompt_build
import pair_stats
import paragraph_split
import search_normalize
import time_train_limits
import trainer
import vision_label_check
from assist_ops2 import _call_checked, _need_int, _need_list, _need_number, _need_str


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


# {"責務":{"utility_label_check_op":"画像のクラス名の一覧から、空・重複・長すぎる名前の問題を求める（op: utility_label_check）"},
#  "処理":["labels が列かを検査する","max_len が省略されていれば 64 とし、vision_label_check.check_labels に渡す","問題の文の列を problems として返す"],
#  "引数":{"req":"labels（クラス名の文字列の列）、max_len（任意。名前の文字数の上限。既定 64）"},
#  "戻り値":{"dict":"problems（問題の文の列。問題が無ければ空の列）"},
#  "副作用":"なし",
#  "エラー":"labels が列でない・要素が文字列でない・max_len が 1 以上の int でない場合は trainer.InputError"}
def utility_label_check_op(req):
    # 列の型を先に確かめ、省略された上限は既定の 64 にする
    labels = _need_list(req, "labels")
    max_len = req.get("max_len", 64)
    return {"problems": _call_checked(vision_label_check.check_labels, labels, max_len)}


# 推論時学習の上限の検査の op（utility_time_window_check・H05）。time_train_limits.check_limits を補助機能の op として呼べるようにする。
# steps と lr は必須。max_steps（既定 64）と max_lr（既定 1e-2）は省けば既定値を使い、書けば整数・数として検査する。
# {"責務":{"utility_time_window_check_op":"推論時学習の更新回数と学習率が上限の範囲内かを検査し、結果を返す（op: utility_time_window_check）"},
#  "処理":["steps を整数、lr を数として確かめる","max_steps・max_lr があれば型を確かめ、無ければ既定値を使う","time_train_limits.check_limits に渡し、結果を辞書にする"],
#  "引数":{"req":"steps（整数）、lr（数）、任意で max_steps（整数）と max_lr（数）"},
#  "戻り値":{"dict":"ok（真）・steps・lr の辞書"},
#  "副作用":"なし（学習の状態や資源には触れない）",
#  "エラー":"型が誤っている場合は trainer.InputError。範囲外も check_limits の ValueError を trainer.InputError にして返す"}
def utility_time_window_check_op(req):
    # 必須の項目の型を先に確かめる
    steps = _need_int(req, "steps")
    lr = _need_number(req, "lr")
    # 上限は省けば既定値、書けば型を確かめてから使う
    max_steps = _need_int(req, "max_steps") if "max_steps" in req else 64
    max_lr = _need_number(req, "max_lr") if "max_lr" in req else 1e-2
    # 範囲の検査は部品の関数に任せ、ValueError・TypeError を入力の誤りにする
    got_steps, got_lr = _call_checked(time_train_limits.check_limits, steps, lr, max_steps, max_lr)
    return {"ok": True, "steps": got_steps, "lr": got_lr}


# 検索用の語句の正規化の op（utility_search_normalize・S01）。search_normalize.normalize_term を補助機能の op として呼べるようにする。
# 要求の text を正規化し、{"text": 正規化後の文字列} を返す。学習の状態や資源には触れない。
# {"責務":{"utility_search_normalize_op":"検索用の語句を NFKC・小文字・空白の統一で正規化し、結果を返す（op: utility_search_normalize）"},
#  "処理":["text が str かを検査する","search_normalize.normalize_term に渡し、結果を text の辞書にする"],
#  "引数":{"req":"text（正規化する語句の文字列）"},
#  "戻り値":{"dict":"text（正規化した文字列。空白だけの入力は空文字）"},
#  "副作用":"なし（学習の状態や資源には触れない）",
#  "エラー":"text が文字列でない場合は trainer.InputError（400）"}
def utility_search_normalize_op(req):
    # 型を先に確かめ、部品の検査へ渡す
    text = _need_str(req, "text")
    return {"text": _call_checked(search_normalize.normalize_term, text)}


# 段落の境界で文字数以内の塊に分ける純粋な関数（paragraph_split.split_by_paragraph）を、補助機能の op として呼べるようにする。
# {"責務":{"utility_paragraph_split_op":"長文を段落の境界で、指定の文字数以内の塊の列に分ける（op: utility_paragraph_split）"},
#  "処理":["text が文字列、max_chars が整数かを検査する","paragraph_split.split_by_paragraph に渡し、塊の列を chunks として返す"],
#  "引数":{"req":"text（分ける本文の文字列）、max_chars（1 以上の整数。一つの塊の文字数の上限）"},
#  "戻り値":{"dict":"chunks（塊の文字列の list。空の本文なら空の list）"},
#  "副作用":"なし（学習の状態や資源には触れない）",
#  "エラー":"型が誤っている・max_chars が 1 未満の場合は trainer.InputError"}
def utility_paragraph_split_op(req):
    # 必須の項目の型を先に確かめる
    text = _need_str(req, "text")
    max_chars = _need_int(req, "max_chars")
    # 上限の値の検査は部品の関数に任せ、ValueError を入力の誤りにする
    return {"chunks": _call_checked(paragraph_split.split_by_paragraph, text, max_chars)}


# 画像生成の指示文の整形の op（utility_image_prompt・N01）。image_prompt_build.build_image_prompt を補助機能の op として呼べるようにする。
# subject は必須、style と size は省略可。size は [幅, 高さ] の整数の列で受ける。
# {"責務":{"utility_image_prompt_op":"主題・画風・寸法から画像生成の指示文を作り、結果を返す（op: utility_image_prompt）"},
#  "処理":["subject が文字列かを検査する","style と size は省略（None）も許し、書けば型を確かめる","image_prompt_build.build_image_prompt に渡し、prompt として返す"],
#  "引数":{"req":"subject（必須・空不可の文字列）、style（任意の文字列）、size（任意の [幅, 高さ] の整数の列。各 1 以上）"},
#  "戻り値":{"dict":"prompt（指示文の文字列）"},
#  "副作用":"なし（学習の状態や資源には触れない）",
#  "エラー":"型や値が誤っている場合は trainer.InputError（build_image_prompt の ValueError を入力の誤りにする）"}
def utility_image_prompt_op(req):
    # 主題は必須なので文字列かを先に確かめる
    subject = _need_str(req, "subject")
    # 画風と寸法は省けば None とし、書けば型を確かめてから部品へ渡す
    style = _need_str(req, "style") if req.get("style") is not None else None
    size = None
    if req.get("size") is not None:
        size = tuple(_need_list(req, "size"))
    return {"prompt": _call_checked(image_prompt_build.build_image_prompt, subject, style, size)}


# 第十四陣（W10）の op の名前と関数の対応。serve_main は OPS の名前を許可リスト（LEARN_OPS）と照らして登録する
# 対訳の統計の op（utility_pair_stats）と画像のクラス名の検査の op（utility_label_check・H04）も同じ OPS に並べる。許可リストへの追加は配線の単位で行う
# 推論時学習の上限の op（utility_time_window_check・H05）も同じ OPS に並べる
# 段落の境界で分ける op（utility_paragraph_split・P01）も同じ OPS に並べる
# 検索用の語句の正規化の op（utility_search_normalize・S01）も同じ OPS に並べる
OPS = {
    "utility_annotation_position": utility_annotation_position_op,
    "utility_pair_stats": utility_pair_stats_op,
    "utility_label_check": utility_label_check_op,
    "utility_time_window_check": utility_time_window_check_op,
    "utility_search_normalize": utility_search_normalize_op,
    "utility_paragraph_split": utility_paragraph_split_op,
    # 画像生成の指示文の op（N01）も同じ OPS に並べる
    "utility_image_prompt": utility_image_prompt_op,
}
