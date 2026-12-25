"""Issue #154 の補助操作（utility_entropy・utility_adaptive_steps）を提供するモジュールです。

各操作は dict を受け取り dict を返します。adaptive_compute の純粋関数を呼ぶだけで、
入出力の形式の検査と、欠けたキーの報告を担当します。
"""

from adaptive_compute import choose_steps, entropy


# {"責務":"引数 params が dict であることと、必要なキーがあることを検査する","処理":["params が dict か検査する","必要なキーが全て存在するか検査する","欠けたキーがあれば日本語のエラーにする"],"引数":{"params":"操作への入力 dict","required":"必要なキー名のリスト"},"戻り値":"None（検査を通った場合）","エラー":"params が dict でない時は TypeError、キーが欠けた時は ValueError（日本語）"}
def _require_keys(params, required):
    if not isinstance(params, dict):
        raise TypeError("params は dict である必要があります")
    missing = [key for key in required if key not in params]
    if missing:
        raise ValueError("必要なキーがありません: " + ", ".join(missing))


# {"責務":"確率分布のエントロピーを計算する補助操作","処理":["params が dict で probs キーを持つか検査する","adaptive_compute.entropy で計算する"],"引数":{"params":"{\"probs\": 確率のリスト}"},"戻り値":"{\"entropy\": エントロピー（nat）}","エラー":"params が dict でない時は TypeError、probs が無い・不正な時は ValueError（日本語）"}
def run_entropy(params):
    _require_keys(params, ["probs"])
    # 検証は entropy 側で行い、その ValueError をそのまま送出する
    return {"entropy": entropy(params["probs"])}


# {"責務":"不確実性と予算から実行ステップ数を決める補助操作","処理":["params が dict で uncertainty と budget を持つか検査する","min_steps と max_steps は省略時に 1 と 8 を使う","adaptive_compute.choose_steps で計算する"],"引数":{"params":"{\"uncertainty\": 不確実性, \"budget\": 予算, \"min_steps\": 省略可（既定 1）, \"max_steps\": 省略可（既定 8）}"},"戻り値":"{\"steps\": 実行ステップ数（int）}","エラー":"params が dict でない時は TypeError、必要なキーが無い・値が不正な時は ValueError（日本語）"}
def run_adaptive_steps(params):
    _require_keys(params, ["uncertainty", "budget"])
    min_steps = params.get("min_steps", 1)
    max_steps = params.get("max_steps", 8)
    steps = choose_steps(
        params["uncertainty"],
        params["budget"],
        min_steps=min_steps,
        max_steps=max_steps,
    )
    return {"steps": steps}


# 操作名から実装関数への対応表（Issue #154 の補助操作）
OPS = {
    "utility_entropy": run_entropy,
    "utility_adaptive_steps": run_adaptive_steps,
}
