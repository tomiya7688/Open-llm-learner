# 操作の一覧（action_catalog）の検索と組み合わせ判定を、要求の辞書から呼べる op にまとめる（Issue #92）。
# {"責務":"検索と組み合わせの二つの op を辞書で公開し、要求の辞書の項目を検査して部品の関数に渡す。ファイルや学習の状態には触れない",
#  "処理":["要求が dict か確かめる","必要な項目があるか確かめる","action_catalog の関数に CATALOG を渡して結果を辞書にして返す"],
#  "引数":{"params":"要求の辞書（run_action_search は text、run_action_combine は first と second）"},
#  "戻り値":{"run_action_search":"{\"ids\": 一致した id の list}","run_action_combine":"{\"result\": {\"ok\": 真偽値, \"reason\": 日本語の理由}}"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":"要求が dict でない時は TypeError、項目が無い時は ValueError（日本語）"}
import action_catalog


# {"責務":"要求の辞書に必要な項目があるかを検査する",
#  "処理":["各項目名が辞書に含まれるか確かめる","無ければ日本語のメッセージで ValueError にする"],
#  "引数":{"params":"要求の辞書","names":"必要な項目名の tuple"},
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"項目が無い時は ValueError（日本語）"}
def _need_keys(params, names):
    # 一つずつ確かめ、無い項目名を先頭から伝える
    for name in names:
        if name not in params:
            raise ValueError(f"要求に {name} がありません")


# {"責務":"要求の辞書が dict かを検査する",
#  "処理":["params が dict か確かめる"],
#  "引数":{"params":"要求の値"},
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"dict でない時は TypeError"}
def _need_dict(params):
    if not isinstance(params, dict):
        raise TypeError("要求は辞書で指定してください")


# {"責務":"操作の検索の op。text を含む操作の id を返す",
#  "処理":["要求が dict か確かめる","text の項目があるか確かめる","action_catalog.search に CATALOG と text を渡す"],
#  "引数":{"params":"{\"text\": 検索する語}"},
#  "戻り値":"{\"ids\": 一致した id の list}",
#  "副作用":"なし",
#  "エラー":"params が dict でない時は TypeError。text が無い、空、文字列でない時は ValueError（日本語）"}
def run_action_search(params):
    _need_dict(params)
    _need_keys(params, ("text",))
    ids = action_catalog.search(action_catalog.CATALOG, params["text"])
    return {"ids": ids}


# {"責務":"二つの操作を組み合わせられるかを判定する op",
#  "処理":["要求が dict か確かめる","first と second の項目があるか確かめる","action_catalog.combine に CATALOG と二つの id を渡す"],
#  "引数":{"params":"{\"first\": 一つ目の id, \"second\": 二つ目の id}"},
#  "戻り値":"{\"result\": {\"ok\": 真偽値, \"reason\": 日本語の理由}}",
#  "副作用":"なし",
#  "エラー":"params が dict でない時は TypeError。first か second が無い時や型が違う時は ValueError（日本語）"}
def run_action_combine(params):
    _need_dict(params)
    _need_keys(params, ("first", "second"))
    result = action_catalog.combine(params["first"], params["second"], action_catalog.CATALOG)
    return {"result": result}


# 名前から op の関数を引くための登録の辞書
# {"責務":"op の名前と関数の対応を持つ","処理":["二つの名前を関数に結び付ける"],"引数":{},"戻り値":"名前をキー、関数を値とする辞書","副作用":"なし","エラー":"なし"}
OPS = {
    "utility_action_search": run_action_search,
    "utility_action_combine": run_action_combine,
}
