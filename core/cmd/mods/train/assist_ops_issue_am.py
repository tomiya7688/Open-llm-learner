# 成果物メタ情報とレシピの契約検査（#65・#81）を、学習の要求の op として呼べるようにする入口。
# {"責務":{"module":"artifact_contract.check_all を要求の辞書から呼べる op にまとめる。学習の状態や資源には触れない",
#  "処理":["要求の型を検査する","check_all に meta と recipe を渡し、結果を辞書にして返す"],
#  "引数":{"params":"meta と recipe を持つ要求の辞書"},
#  "戻り値":{"result":"check_all の結果（ok と problems）"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":"要求の型や項目の誤りは ValueError（日本語）または TypeError"}
import artifact_contract


# {"責務":{"_require_key":"要求の辞書に必要な項目があるかを検査する"},
#  "処理":["項目が無ければ日本語の ValueError を送出する"],
#  "引数":{"params":"要求の辞書","key":"必要な項目の名前"},
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"項目が無い時は ValueError（日本語）"}
def _require_key(params, key):
    # 項目が無い時は、どの項目が欠けたかを示して止める
    if key not in params:
        raise ValueError(f"{key} は必須です")


# {"責務":{"run_contract_check":"要求の meta と recipe を契約検査に渡し、合否と問題の一覧を返す"},
#  "処理":["要求が辞書かを確かめ、違えば TypeError にする","meta と recipe が揃っているかを確かめる","artifact_contract.check_all の結果を result に入れて返す"],
#  "引数":{"params":"meta と recipe を持つ要求の辞書"},
#  "戻り値":{"result":"{\"ok\": 真偽値, \"problems\": 問題の文の list}"},
#  "副作用":"なし",
#  "エラー":"params が辞書でない時は TypeError。meta・recipe が無い時や辞書でない時は ValueError（日本語）"}
def run_contract_check(params):
    # 要求の型が辞書でなければ、項目の確認ができないので型の誤りとして止める
    if not isinstance(params, dict):
        raise TypeError("params は辞書で指定してください")
    _require_key(params, "meta")
    _require_key(params, "recipe")
    return {"result": artifact_contract.check_all(params["meta"], params["recipe"])}


# 学習の要求の op 名と処理の対応表
OPS = {"utility_contract_check": run_contract_check}
