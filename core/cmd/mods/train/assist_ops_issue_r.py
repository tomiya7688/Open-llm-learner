"""Issue #148 の補助操作（グラフ検査・CIR変換）を assist の操作として提供します。

各操作は params 辞書の "graph" キーからグラフを受け取り、結果を辞書で返します。
処理の本体は issue148_graph にあり、この層は入出力の形を整えるだけです。
"""

from issue148_graph import to_cir, validate_graph


# {"責務":"paramsから必須キーgraphの値を取り出す","処理":["paramsが辞書か確かめる","graphキーがあるか確かめる","graphの値を返す"],"引数":{"params":"操作への入力辞書"},"戻り値":"graphキーの値（グラフ辞書）","エラー":"paramsが辞書でない時はTypeError、graphキーが無い時はValueErrorを送出する"}
def _require_graph(params):
    if not isinstance(params, dict):
        raise TypeError("paramsは辞書である必要があります。")
    if "graph" not in params:
        raise ValueError("必須キー graph がありません。")
    return params["graph"]


# {"責務":"グラフの問題点を検査して返す（utility_graph_validate操作）","処理":["paramsからgraphを取り出す","validate_graphで検査する","問題の一覧をproblemsキーに入れて返す"],"引数":{"params":"graphキーを持つ入力辞書"},"戻り値":"{\"problems\": 問題の日本語メッセージのリスト}","エラー":"paramsが辞書でない時はTypeError、graphキーが無い時はValueErrorを送出する"}
def run_graph_validate(params):
    graph = _require_graph(params)
    return {"problems": validate_graph(graph)}


# {"責務":"グラフをCIRの行リストに変換して返す（utility_graph_cir操作）","処理":["paramsからgraphを取り出す","to_cirで行リストに変換する","行リストをlinesキーに入れて返す"],"引数":{"params":"graphキーを持つ入力辞書"},"戻り値":"{\"lines\": CIRの行のリスト}","エラー":"paramsが辞書でない時はTypeError、graphキーが無い時やグラフが不正な時はValueErrorを送出する"}
def run_graph_cir(params):
    graph = _require_graph(params)
    return {"lines": to_cir(graph)}


# 操作名から実行関数への対応表です。assist の登録口はこの辞書を読みます。
OPS = {
    "utility_graph_validate": run_graph_validate,
    "utility_graph_cir": run_graph_cir,
}
