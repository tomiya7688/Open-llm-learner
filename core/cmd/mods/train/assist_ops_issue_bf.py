"""Issue #43 の能力照合を配信 op として登録するモジュールです。

配信の入口は OPS の鍵（op 名）で呼び分けます。学習の状態やモデルには触れず、
capability_match の純粋な関数だけを使います。
"""

import capability_match

# 配信 op の一覧です。キーは op 名、値は params を受けて結果の辞書を返す関数です。
OPS = {}


# {"責務":"モデルの宣言の一覧から、要求を満たすモデルの名前を返す配信 op","処理":["params が辞書かを確かめる","records と required の鍵があるかを確かめる","records の各要素を make_record で検査する","best_models で要求を満たすモデルを並べる"],"引数":{"params":"records（モデル宣言の一覧）と required（能力の名前から必要な水準への辞書）を持つ辞書"},"戻り値":"{\"best\": [モデルの名前, ...]}","副作用":"なし","エラー":"params が辞書でない時 TypeError、鍵がない・値が誤る時 ValueError（日本語）","補足":"学習の状態には触れない"}
def run_capability_match(params):
    # 入力は辞書でなければならない
    if not isinstance(params, dict):
        raise TypeError("入力は辞書で指定してください")
    # 必要な鍵があるかを確かめる
    for key in ("records", "required"):
        if key not in params:
            raise ValueError(f"入力に {key} がありません")
    records = params["records"]
    if not isinstance(records, list):
        raise ValueError("records は一覧で指定してください")
    # 各宣言を make_record で検査してから照合する
    normalized = []
    for raw in records:
        if not isinstance(raw, dict) or "model" not in raw or "capabilities" not in raw:
            raise ValueError("各 record は model と capabilities を持つ辞書で指定してください")
        normalized.append(capability_match.make_record(raw["model"], raw["capabilities"]))
    best = capability_match.best_models(normalized, params["required"])
    return {"best": best}


OPS["utility_capability_match"] = run_capability_match
