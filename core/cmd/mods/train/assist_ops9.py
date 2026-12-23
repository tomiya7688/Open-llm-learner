# 補足説明（注記）の挿入位置の純粋な関数（annotation_position.pick_annotation_positions）を、学習の要求の op として呼べるようにする入口（W10）。
# 学習の状態や資源には触れず、結果は JSON にできる値で返す。
# {"責務":"注記の挿入位置の部品を、要求の辞書から呼べる op にまとめる。学習の状態には触れない",
#  "処理":["要求の項目を検査する（assist_ops2 の検査の部品を使う）","部品の関数に渡し、結果を返す","部品の ValueError・TypeError は trainer.InputError にして、400 の error として返す"],
#  "引数":{"req":"op の要求の辞書（utility_annotation_position の形は下の関数の説明を参照）"},
#  "戻り値":{"utility_annotation_position":"items（term と position の辞書の列）"},
#  "副作用":{"ファイル":"なし","通信":"なし。利用者の文章は引数と戻り値の中だけで扱う"},
#  "エラー":"入力の誤りは trainer.InputError（ValueError の派生）"}
import annotation_position
import checkpoint_keep_policy
import evacuation_plan_op
import generation_length_stats
import image_prompt_build
import image_size_check
import pair_stats
import paragraph_split
import proofread_rule_priority
import rule_table_check
import search_normalize
import text_bad_chars
import time_train_limits
import trainer
import vision_label_check
from assist_ops2 import _call_checked, _need_dict, _need_int, _need_list, _need_number, _need_str


# {"責務":{"utility_annotation_position_op":"本文と注記の対象の語の一覧から、補足説明の挿入位置を求める（op: utility_annotation_position）"},
#  "処理":["text が文字列、terms が列かを検査する","annotation_position.pick_annotation_positions に渡し、items の項目にする"],
#  "引数":{"req":"text（注記を入れる本文の文字列）、terms（注記の対象の語の文字列の列。空文字列は不可）"},
#  "戻り値":{"dict":"items（term と position の辞書の列。position は語の終わりの直後の 0 始まりの位置で昇順）"},
#  "副作用":"なし",
#  "エラー":"text が文字列でない、terms が列でない、語が文字列でない・空文字列の場合は trainer.InputError"}
def utility_annotation_position_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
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
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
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
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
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
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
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
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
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
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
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
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    # 主題は必須なので文字列かを先に確かめる
    subject = _need_str(req, "subject")
    # 画風と寸法は省けば None とし、書けば型を確かめてから部品へ渡す
    style = _need_str(req, "style") if req.get("style") is not None else None
    size = None
    if req.get("size") is not None:
        size = tuple(_need_list(req, "size"))
    return {"prompt": _call_checked(image_prompt_build.build_image_prompt, subject, style, size)}


# 第十六陣（W16〜W19）の純粋関数の op。既存の部品（evacuation_plan_op・rule_table_check・text_bad_chars・
# generation_length_stats・checkpoint_keep_policy・proofread_rule_priority・image_size_check）を、要求の辞書から呼べる形にする。
# どの op も学習の状態・ファイル・通信には触れず、部品の ValueError・TypeError は _call_checked で trainer.InputError（400）にする。


# {"責務":{"utility_evacuation_plan_wrap_op":"退避計画の読取り op の結果に、件数と合計の一行（summary）を足して返す（op: utility_evacuation_plan・W16）"},
#  "処理":["evacuation_plan_op.utility_evacuation_plan_op で退避対象と合計バイトを求める（ValueError は入力の誤り）","その結果を evacuation_plan_op.format_evacuation_summary に渡し、一行の文を作る","結果の辞書に summary を足して返す"],
#  "引数":{"req":"generations（[{name, step, bytes}]）・free_bytes（int）・need_bytes（int）"},
#  "戻り値":{"dict":"items（[{name, bytes}]）・total_bytes（int）・summary（日本語の一行）"},
#  "副作用":"なし（ファイルには触れない）",
#  "エラー":"項目の欠けや型・値の誤りは trainer.InputError"}
def utility_evacuation_plan_wrap_op(req):
    # 退避計画を求め、その結果の一行を足す（一行の文は結果の件数と合計を使うので、先に計画を求める）
    result = _call_checked(evacuation_plan_op.utility_evacuation_plan_op, req)
    summary = _call_checked(evacuation_plan_op.format_evacuation_summary, result)
    return dict(result, summary=summary)


# {"責務":{"utility_rule_table_check_op":"文書ルールの規則表の各行に、規則の種類・対象・内容が揃っているかを検査する（op: utility_rule_table_check・W17）"},
#  "処理":["rows が列かを検査する","rule_table_check.check_rule_rows に渡し、問題の説明文の列を得る","問題の有無（ok）と説明文の列（problems）を返す"],
#  "引数":{"req":"rows（{rule_kind, target, content} の辞書の列）"},
#  "戻り値":{"dict":"ok（問題が無ければ真）・problems（説明文の列。N行目: 〇〇が空です）"},
#  "副作用":"なし",
#  "エラー":"rows が列でない・要素が辞書でない場合は trainer.InputError"}
def utility_rule_table_check_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    # 行の列の型を先に確かめ、部品の検査へ渡す
    rows = _need_list(req, "rows")
    problems = _call_checked(rule_table_check.check_rule_rows, rows)
    return {"ok": not problems, "problems": problems}


# {"責務":{"utility_bad_text_op":"行の列から、制御文字と置換文字 U+FFFD を含む行を行番号つきで求める（op: utility_bad_text・W18）"},
#  "処理":["lines が列かを検査する","text_bad_chars.find_bad_text に渡し、問題のある行の一覧を得る","問題の有無（ok）と一覧（problems）を返す"],
#  "引数":{"req":"lines（文字列の列）"},
#  "戻り値":{"dict":"ok（問題が無ければ真）・problems（{line（1 始まり）, reason} の列）"},
#  "副作用":"なし",
#  "エラー":"lines が列でない・要素が文字列でない場合は trainer.InputError"}
def utility_bad_text_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    # 行の列の型を先に確かめ、部品の検査へ渡す
    lines = _need_list(req, "lines")
    problems = _call_checked(text_bad_chars.find_bad_text, lines)
    return {"ok": not problems, "problems": problems}


# {"責務":{"utility_length_histogram_op":"生成文の文字数を区間ごとの件数に数える（op: utility_length_histogram・W18）"},
#  "処理":["texts が列、bin_size が整数かを検査する","generation_length_stats.length_histogram に渡す","区間の下限をキーにした辞書を、区間の昇順の行（from・count）の列にする"],
#  "引数":{"req":"texts（生成文の文字列の列）、bin_size（区間の幅。1 以上の整数）"},
#  "戻り値":{"dict":"bins（{from（区間の下限）, count（件数）} の列。昇順）"},
#  "副作用":"なし",
#  "エラー":"型や値が誤っている場合は trainer.InputError"}
def utility_length_histogram_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    # 必須の項目の型を先に確かめる
    texts = _need_list(req, "texts")
    bin_size = _need_int(req, "bin_size")
    histogram = _call_checked(generation_length_stats.length_histogram, texts, bin_size)
    # 辞書を JSON にできる行の列にする（キーは昇順で入っている）
    return {"bins": [{"from": start, "count": count} for start, count in histogram.items()]}


# {"責務":{"utility_checkpoint_keep_op":"チェックポイントの件数と合計容量の上限内で、残すものと消すものを決める（op: utility_checkpoint_keep・W18）"},
#  "処理":["sizes が辞書、max_count と max_bytes が整数かを検査する","checkpoint_keep_policy.plan_checkpoint_keep に渡す","keep（残す名前）と delete（消す名前）の列を返す"],
#  "引数":{"req":"sizes（ファイル名からバイト数への辞書）、max_count（残す件数の上限）、max_bytes（残す合計バイトの上限）"},
#  "戻り値":{"dict":"keep（残す名前の列・新しい順）・delete（消す名前の列・新しい順）"},
#  "副作用":"なし（ファイルは消さない。消すかどうかの計画だけを返す）",
#  "エラー":"型や値が誤っている場合は trainer.InputError"}
def utility_checkpoint_keep_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    # 必須の項目の型を先に確かめる
    sizes = _need_dict(req, "sizes")
    max_count = _need_int(req, "max_count")
    max_bytes = _need_int(req, "max_bytes")
    return _call_checked(checkpoint_keep_policy.plan_checkpoint_keep, sizes, max_count, max_bytes)


# {"責務":{"utility_proofread_priority_op":"校正ルールの候補の重なりを優先度で一つに決める（op: utility_proofread_priority・W18）"},
#  "処理":["matches が列かを検査する","proofread_rule_priority.resolve_proofread_rules に渡す","残した候補の列（start の昇順）を返す"],
#  "引数":{"req":"matches（{start, end, priority, rule} の辞書の列）"},
#  "戻り値":{"dict":"matches（残した候補の列。start の昇順）"},
#  "副作用":"なし",
#  "エラー":"候補の key や型・範囲が誤っている場合は trainer.InputError"}
def utility_proofread_priority_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    # 候補の列の型を先に確かめ、部品の解決へ渡す
    matches = _need_list(req, "matches")
    return {"matches": _call_checked(proofread_rule_priority.resolve_proofread_rules, matches)}


# {"責務":{"utility_image_size_op":"画像の幅と高さが、上限・倍数の規則に合うかを検査する（op: utility_image_size・W19）"},
#  "処理":["width と height が整数かを検査する","max_side（既定 2048）と multiple_of（既定 8）を、省けば既定値にして整数として確かめる","image_size_check.check_image_size に渡し、問題の説明文の列を返す"],
#  "引数":{"req":"width・height（整数）、任意で max_side（整数）と multiple_of（整数）"},
#  "戻り値":{"dict":"ok（問題が無ければ真）・problems（問題の説明文の列）"},
#  "副作用":"なし",
#  "エラー":"型が誤っている・値が 1 未満の場合は trainer.InputError"}
def utility_image_size_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    # 幅と高さは必須なので、整数かを先に確かめる
    width = _need_int(req, "width")
    height = _need_int(req, "height")
    # 上限と倍数は省けば既定値、書けば整数として確かめてから使う
    max_side = _need_int(req, "max_side") if "max_side" in req else 2048
    multiple_of = _need_int(req, "multiple_of") if "multiple_of" in req else 8
    problems = _call_checked(image_size_check.check_image_size, width, height, max_side, multiple_of)
    return {"ok": not problems, "problems": problems}


# 第十六陣（W16〜W19）の op も同じ OPS に並べる（serve_main は許可リスト LEARN_OPS と照らして登録する）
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
    # 第十六陣（W16〜W19）の七つの op（退避計画・規則表・不正文字・文字数の分布・残すチェックポイント・校正の優先度・画像の寸法）
    "utility_evacuation_plan": utility_evacuation_plan_wrap_op,
    "utility_rule_table_check": utility_rule_table_check_op,
    "utility_bad_text": utility_bad_text_op,
    "utility_length_histogram": utility_length_histogram_op,
    "utility_checkpoint_keep": utility_checkpoint_keep_op,
    "utility_proofread_priority": utility_proofread_priority_op,
    "utility_image_size": utility_image_size_op,
}
