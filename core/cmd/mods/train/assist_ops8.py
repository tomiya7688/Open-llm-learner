# 対訳表の整合（check_glossary）と校正の差分（proofread_diff）の二つの純粋な関数を、学習の要求から呼べる op にする入口（W05）。
# 学習の状態や資源には触れず、結果は JSON にできる値で返す。
# {"責務":"用語集の検査と校正の差分の二つの部品を、要求の辞書から呼べる op にまとめる。学習の状態には触れない",
#  "処理":["要求の項目を検査する（assist_ops2 の検査の部品を使う）","部品の関数に渡し、結果を返す","部品の ValueError・TypeError は trainer.InputError にして、400 の error として返す"],
#  "引数":{"req":"各 op の要求の辞書（op ごとの形は各 utility_* の説明を参照）"},
#  "戻り値":{"各 op":"部品の戻り値（各 op の説明を参照）"},
#  "副作用":{"ファイル":"なし","通信":"なし。利用者の文章は引数と戻り値の中だけで扱う"},
#  "エラー":"入力の誤りは trainer.InputError（ValueError の派生）"}
import glossary_check
import proofread_diff
import trainer
from assist_ops2 import _call_checked, _need_list, _need_str


# {"責務":{"utility_glossary_check_op":"対訳の列と用語集から、訳語が使われていない組を求める（op: utility_glossary_check）"},
#  "処理":["pairs が列、glossary が辞書かを検査する","glossary_check.check_glossary に渡す"],
#  "引数":{"req":"pairs（{source, target} の dict の列）と glossary（原語→訳語の dict）"},
#  "戻り値":{"dict":"ok（欠けが無ければ true）と missing（index と term の列）"},
#  "副作用":"なし",
#  "エラー":"型や中身の誤りは trainer.InputError"}
def utility_glossary_check_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    # 型を先に確かめ、部品の判定へ渡す
    pairs = _need_list(req, "pairs")
    glossary = req.get("glossary")
    if not isinstance(glossary, dict):
        raise trainer.InputError("glossary は辞書で指定してください")
    return _call_checked(glossary_check.check_glossary, pairs, glossary)


# {"責務":{"utility_proofread_diff_op":"原文と修正文の文字単位の差分を求める（op: utility_proofread_diff）"},
#  "処理":["original と revised が文字列かを検査する","proofread_diff.proofread_diff に渡す"],
#  "引数":{"req":"original（修正前の文字列）と revised（修正後の文字列）"},
#  "戻り値":{"items":"差分の列（op・old・new・start の dict）。同一なら空の列"},
#  "副作用":"なし",
#  "エラー":"文字列でない時は trainer.InputError"}
def utility_proofread_diff_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    # 両方が文字列であることを先に確かめる
    original = _need_str(req, "original")
    revised = _need_str(req, "revised")
    return {"items": _call_checked(proofread_diff.proofread_diff, original, revised)}


# 第十三陣（W05）の op の名前と関数の対応。serve_main は OPS の名前を許可リスト（LEARN_OPS）と照らして登録する
OPS = {
    "utility_glossary_check": utility_glossary_check_op,
    "utility_proofread_diff": utility_proofread_diff_op,
}
