# 学習データの作成の四つの部品（U3901・U3902・U3903・U3904）を、学習の要求の op として呼べるようにする入口（U4001・U4002）。
# {"責務":"文書の区間分け・コードの記録・ルールの組・翻訳の JSONL の検査の四つの部品を、要求の辞書から呼べる op にまとめる。学習の状態や資源には触れない",
#  "処理":["要求の項目を検査する（assist_ops2 の検査の部品を使う）","部品の関数に渡し、結果を JSON にできる値で返す","部品の ValueError・TypeError は trainer.InputError にして、400 の error として返す"],
#  "引数":{"req":"各 op の要求の辞書（op ごとの形は各 utility_*_op の説明を参照）"},
#  "戻り値":{"各 op":"部品の戻り値（各 op の説明を参照）"},
#  "副作用":{"ファイル":"なし","通信":"なし。利用者の文章や表は引数と戻り値の中だけで扱う"},
#  "エラー":"入力の誤りは trainer.InputError（ValueError の派生）"}
import code_dataset
import rule_dataset
import text_dataset
import trainer
import translation_jsonl
from assist_ops2 import _call_checked, _need_list


# {"責務":{"utility_text_chunks_op":"文書の列を、上限字数と重ねる字数の区間に分ける（op: utility_text_chunks）"},
#  "処理":["files が列かを検査する","max_chars と overlap は省略時に既定値（2000 と 200）を使う","text_dataset.chunks_from_files に渡す"],
#  "引数":{"req":"files（[{name, text}] の列）、max_chars（区間の上限字数、省略可）、overlap（重ねる字数、省略可）"},
#  "戻り値":"区間の列（[{source, index, text}] の列）",
#  "副作用":"なし",
#  "エラー":"files の形、字数の範囲や overlap >= max_chars の誤りは trainer.InputError"}
def utility_text_chunks_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    files = _need_list(req, "files")
    max_chars = req.get("max_chars", 2000)
    overlap = req.get("overlap", 200)
    return _call_checked(text_dataset.chunks_from_files, files, max_chars, overlap)


# {"責務":{"utility_code_records_op":"コードのファイルの列を、拡張子から決めた言語の印を付けた学習データにする（op: utility_code_records）"},
#  "処理":["files が列かを検査する","code_dataset.code_records に渡す"],
#  "引数":{"req":"files（[{path, text}] の列）"},
#  "戻り値":"学習データの列（[{language, path, text}] の列）",
#  "副作用":"なし",
#  "エラー":"files の形、path が空、text の誤りは trainer.InputError"}
def utility_code_records_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    files = _need_list(req, "files")
    return _call_checked(code_dataset.code_records, files)


# {"責務":{"utility_rule_pairs_op":"ルール文と例文から、例文ごとの prompt と completion の組を作る（op: utility_rule_pairs）"},
#  "処理":["rules が列かを検査する","rule_dataset.rule_pairs に渡す"],
#  "引数":{"req":"rules（[{rule, examples: [{input, output}]}] の列）"},
#  "戻り値":"組の列（[{prompt, completion}] の列）",
#  "副作用":"なし",
#  "エラー":"rules の形、例文が無い、空の文字列を含む時は trainer.InputError"}
def utility_rule_pairs_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    rules = _need_list(req, "rules")
    return _call_checked(rule_dataset.rule_pairs, rules)


# {"責務":{"utility_translation_check_op":"翻訳の JSONL の行を検査し、正しい行の数と問題の行番号・理由を求める（op: utility_translation_check）"},
#  "処理":["lines が列かを検査する","translation_jsonl.check_pairs に渡す"],
#  "引数":{"req":"lines（JSONL の 1 行ずつの文字列の列）"},
#  "戻り値":"{ok: 正しい行の数, errors: [{line, reason}]}",
#  "副作用":"なし",
#  "エラー":"lines が列でない、要素が文字列でない時は trainer.InputError"}
def utility_translation_check_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    lines = _need_list(req, "lines")
    return _call_checked(translation_jsonl.check_pairs, lines)


# 学習データの作成の四つの op の名前と関数の対応。serve_main は OPS の名前を許可リスト（LEARN_OPS）と照らして登録する
OPS = {
    "utility_text_chunks": utility_text_chunks_op,
    "utility_code_records": utility_code_records_op,
    "utility_rule_pairs": utility_rule_pairs_op,
    "utility_translation_check": utility_translation_check_op,
}
