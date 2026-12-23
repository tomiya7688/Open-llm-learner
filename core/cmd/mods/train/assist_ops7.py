# 書式のひな形（U4111）と記録の表（U4112）の三つの op を、学習の要求から呼べるようにする入口。
# ひな形の差し込み（render）と一覧（names）と、表の文字列化（records_table）を、学習の状態や資源に触れずに呼べるようにする。
# {"責務":"ひな形の差し込み・ひな形の名前の一覧・記録の表の文字列化の三つの部品を、要求の辞書から呼べる op にまとめる。学習の状態には触れない",
#  "処理":["要求の項目を検査する（assist_ops2 の検査の部品を使う）","部品の関数に渡し、結果を JSON にできる値で返す","部品の ValueError・TypeError は trainer.InputError にして、400 の error として返す"],
#  "引数":{"req":"各 op の要求の辞書（op ごとの形は各 utility_* の説明を参照）"},
#  "戻り値":{"各 op":"部品の戻り値（各 op の説明を参照）"},
#  "副作用":{"ファイル":"なし","通信":"なし。利用者の文章や表は引数と戻り値の中だけで扱う"},
#  "エラー":"入力の誤りは trainer.InputError（ValueError の派生）"}
import records_table
import templates
import trainer
from assist_ops2 import _call_checked, _need_dict, _need_list, _need_str, _need_str_list


# {"責務":{"utility_template_render_op":"ひな形の名前と差し込みの値から、完成した文字列を作る（op: utility_template_render）"},
#  "処理":["name が文字列かを検査する","values が辞書かを検査する","templates.render に渡し、ValueError は trainer.InputError にする"],
#  "引数":{"req":"name（ひな形の名前）、values（差し込みの語から値への辞書）"},
#  "戻り値":"差し込みを終えた本文の文字列",
#  "副作用":"なし",
#  "エラー":"name や values の形、未知の名前、差し込みの語の欠けは trainer.InputError"}
def utility_template_render_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    name = _need_str(req, "name")
    values = _need_dict(req, "values")
    return _call_checked(templates.render, name, values)


# {"責務":{"utility_template_names_op":"ひな形の名前の一覧を返す（op: utility_template_names）"},
#  "処理":["templates.list_names で登録の順の名前の一覧を求める"],
#  "引数":{"req":"要求の辞書。項目は使わない（空の辞書でよい）"},
#  "戻り値":"ひな形の名前（str）の一覧",
#  "副作用":"なし",
#  "エラー":"なし"}
def utility_template_names_op(req):
    # 入力の項目は無いが、辞書でない要求は契約違反なので InputError にする
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    return templates.list_names()


# {"責務":{"utility_records_table_op":"記録の列を、Markdown か CSV の表の文字列にする（op: utility_records_table）"},
#  "処理":["records が列で、各件が辞書かを検査する","columns が文字列だけの列かを検査する","format が markdown か csv かを確かめ、それぞれ records_table.to_markdown か to_csv に渡す","他の format は trainer.InputError にする"],
#  "引数":{"req":"records（辞書の列）、columns（列の名前の列）、format（markdown か csv）"},
#  "戻り値":"改行で終わる表の文字列",
#  "副作用":"なし",
#  "エラー":"形の誤り・format の誤り・列の名前の重複は trainer.InputError"}
def utility_records_table_op(req):
    if not isinstance(req, dict):
        raise trainer.InputError("入力は辞書である必要があります")
    records = _need_list(req, "records")
    # 各件は辞書でなければ欄を取り出せないので、先に拒否する
    if not all(isinstance(record, dict) for record in records):
        raise trainer.InputError("records は辞書の列で指定してください")
    columns = _need_str_list(req, "columns")
    fmt = _need_str(req, "format")
    if fmt == "markdown":
        return _call_checked(records_table.to_markdown, records, columns)
    if fmt == "csv":
        return _call_checked(records_table.to_csv, records, columns)
    raise trainer.InputError("format は markdown か csv で指定してください")


# 第十四陣の三つの op の名前と関数の対応。serve_main は OPS の名前を許可リスト（LEARN_OPS）と照らして登録する
OPS = {
    "utility_template_render": utility_template_render_op,
    "utility_template_names": utility_template_names_op,
    "utility_records_table": utility_records_table_op,
}
