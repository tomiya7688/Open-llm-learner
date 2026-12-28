# 評価値の集約（Issue #48）を、要求の op として呼べるようにする入口。標準ライブラリだけを使い、学習の状態や資源には触れない。
import score_aggregate


# {"責務":"評価値の集約の要求を検査し、score_aggregate.aggregate に渡して結果を返す","処理":["params が辞書かを確かめる","scores と weights が必ずあることを確かめる","missing は省略時 skip とする","score_aggregate.aggregate を呼び、結果を result の辞書にして返す"],"引数":{"params":"要求の辞書。scores（名前から評価値）・weights（名前から重み）・missing（任意、skip・zero・error）を持つ"},"戻り値":"{\"result\": aggregate の戻り値}","副作用":"なし","エラー":"params が辞書でない時は TypeError、必須項目の欠落は ValueError（日本語）"}
def run_score_aggregate(params):
    if not isinstance(params, dict):
        raise TypeError("要求は辞書で指定してください")
    # 必須の項目が揃っているかを先に確かめる
    for key in ("scores", "weights"):
        if key not in params:
            raise ValueError(f"{key} が必要です")
    missing = params.get("missing", "skip")
    result = score_aggregate.aggregate(params["scores"], params["weights"], missing=missing)
    return {"result": result}


# 利用者の操作名（utility_score_aggregate）から、処理の関数へ対応づける表。
OPS = {"utility_score_aggregate": run_score_aggregate}
