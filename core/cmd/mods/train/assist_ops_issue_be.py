# 層の逐次読込・専門家キャッシュ・LoRA 計画（#52・#53・#54）を、学習の要求の op として呼べるようにする入口。
# {"責務":{"module":"streaming_plan の 3 つの計画関数を要求の辞書から呼べる op にまとめる。重みの読込・学習・資源には触れない",
#  "処理":["要求が辞書かを確かめる","必要な項目が揃っているかを確かめる","streaming_plan の関数を呼び、結果を辞書にして返す"],
#  "引数":{"params":"各 op に必要な項目を持つ要求の辞書"},
#  "戻り値":{"steps":"層の計画の list","result":"LRU の結果","plan":"LoRA の計画"},
#  "副作用":{"ファイル":"なし","通信":"なし"},
#  "エラー":"params が辞書でない時は TypeError。項目の欠落や値の誤りは ValueError（日本語）"}
import streaming_plan


# {"責務":{"_require_dict":"要求が辞書かを検査する"},"処理":["辞書でなければ TypeError にする"],"引数":{"params":"要求の値"},"戻り値":"なし","副作用":"なし","エラー":"辞書でない時は TypeError（日本語）"}
def _require_dict(params):
    # 項目の確認ができないので、型の誤りとして先に止める
    if not isinstance(params, dict):
        raise TypeError("params は辞書で指定してください")


# {"責務":{"_require_key":"要求の辞書に必要な項目があるかを検査する"},"処理":["項目が無ければ日本語の ValueError を送出する"],"引数":{"params":"要求の辞書","key":"必要な項目の名前"},"戻り値":"なし","副作用":"なし","エラー":"項目が無い時は ValueError（日本語）"}
def _require_key(params, key):
    # どの項目が欠けたかを示して止める
    if key not in params:
        raise ValueError(f"{key} は必須です")


# {"責務":{"run_layer_stream":"層の名前の列と窓の大きさを、逐次読込の計画（steps）にして返す"},"処理":["要求の型と layers・window の項目を検査する","streaming_plan.plan_layer_stream の結果を steps に入れて返す"],"引数":{"params":"layers（層の名前の list）と window（1以上の整数）を持つ辞書"},"戻り値":{"steps":"層の計画の list"},"副作用":"なし","エラー":"params が辞書でない時は TypeError。項目の欠落や値の誤りは ValueError（日本語）"}
def run_layer_stream(params):
    # 要求の検査を済ませてから計画を作る
    _require_dict(params)
    _require_key(params, "layers")
    _require_key(params, "window")
    return {"steps": streaming_plan.plan_layer_stream(params["layers"], params["window"])}


# {"責務":{"run_expert_cache":"アクセス列と容量を LRU キャッシュに通し、結果（hits・misses・resident）を返す"},"処理":["要求の型と accesses・capacity の項目を検査する","streaming_plan.lru_cache の結果を result に入れて返す"],"引数":{"params":"accesses（鍵の list）と capacity（1以上の整数）を持つ辞書"},"戻り値":{"result":"LRU の結果の辞書"},"副作用":"なし","エラー":"params が辞書でない時は TypeError。項目の欠落や値の誤りは ValueError（日本語）"}
def run_expert_cache(params):
    # 要求の検査を済ませてからキャッシュを処理する
    _require_dict(params)
    _require_key(params, "accesses")
    _require_key(params, "capacity")
    return {"result": streaming_plan.lru_cache(params["accesses"], params["capacity"])}


# {"責務":{"run_lora_plan":"LoRA の対象モジュール・rank・step 数から学習の計画を返す"},"処理":["要求の型と modules・rank・steps の項目を検査する","streaming_plan.plan_lora_steps の結果を plan に入れて返す"],"引数":{"params":"modules・rank・steps を持つ辞書"},"戻り値":{"plan":"LoRA の計画の辞書"},"副作用":"なし","エラー":"params が辞書でない時は TypeError。項目の欠落や値の誤りは ValueError（日本語）"}
def run_lora_plan(params):
    # 要求の検査を済ませてから計画を作る
    _require_dict(params)
    _require_key(params, "modules")
    _require_key(params, "rank")
    _require_key(params, "steps")
    return {"plan": streaming_plan.plan_lora_steps(params["modules"], params["rank"], params["steps"])}


# 学習の要求の op 名と処理の対応表
OPS = {
    "utility_layer_stream": run_layer_stream,
    "utility_expert_cache": run_expert_cache,
    "utility_lora_plan": run_lora_plan,
}
