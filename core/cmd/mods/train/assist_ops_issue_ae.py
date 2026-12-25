# 見積もりと実測の照合（estimate_check）を、要求の op として呼べるようにする入口です。
# {"責務":"estimate_check の関数を要求の辞書から呼べる op にまとめる。学習の状態や資源には触れない","処理":["要求の型を検査する","単一の照合か記録の集計かを判定して部品の関数に渡す","結果を辞書にして返す"],"引数":{"params":"op の要求の辞書（{estimate, measured} または {records}）"},"戻り値":{"utility_estimate_check":"{result: 単一照合の結果} または {summary: 記録の集計}"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"入力の誤りは ValueError（日本語）、要求が辞書でない時は TypeError"}
import estimate_check


# {"責務":{"run_estimate_check":"見積もりと実測の照合、または記録の集計を行い結果の辞書を返す"},
#  "処理":["params が辞書かを確かめる","records があれば記録の行を読んで集計する","なければ estimate と measured で単一の照合を行う","必要な項目が無い時は不足の項目名つきで ValueError にする"],
#  "引数":{"params":"要求の辞書。records（行の列）、または estimate と measured を持つ"},
#  "戻り値":"records があれば {\"summary\": 集計}、なければ {\"result\": 照合の結果}",
#  "副作用":"なし",
#  "エラー":"params が辞書でなければ TypeError、項目の不足や不正は ValueError（日本語）"}
def run_estimate_check(params):
    if not isinstance(params, dict):
        raise TypeError("要求は辞書で指定してください")
    # records が与えられた時は記録の集計を優先します。
    if "records" in params:
        lines = params["records"]
        if not isinstance(lines, list):
            raise ValueError("records は列で指定してください")
        return {"summary": estimate_check.summarize(estimate_check.load_records(lines))}
    missing = [key for key in ("estimate", "measured") if key not in params]
    if missing:
        raise ValueError(f"必要な項目がありません: {', '.join(missing)}")
    return {"result": estimate_check.compare_estimate(params["estimate"], params["measured"])}


# {"責務":{"OPS":"op 名と処理関数の対応表"},
#  "処理":["utility_estimate_check を run_estimate_check に対応づける"],
#  "引数":{},
#  "戻り値":"op 名から関数への辞書",
#  "副作用":"なし",
#  "エラー":"なし"}
OPS = {"utility_estimate_check": run_estimate_check}
