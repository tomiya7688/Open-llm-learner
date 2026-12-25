"""Issue #156 の意味ネットワーク操作を補助ツールとして呼び出すための薄いラッパー。

params の dict を受け取り、issue156_semnet の純粋関数へ渡して結果を dict で返す。
"""

from issue156_semnet import spread_activation, top_k


# {"責務":"必要なキーが params に揃っているか確認する","処理":["params が dict か確認する","必要なキーの欠落を列挙する","欠落があれば日本語で例外にする"],"引数":{"params":"操作への入力 dict","keys":"必要なキー名の list"},"戻り値":"なし","エラー":"params が dict でない時は TypeError、キーが欠けている時は ValueError"}
def _require_params(params, keys):
    if not isinstance(params, dict):
        raise TypeError("params は dict である必要があります。")
    # 欠けているキーをまとめて報告し、修正を一度で済むようにする
    missing = [key for key in keys if key not in params]
    if missing:
        raise ValueError("必要なキーが不足しています: " + ", ".join(missing))


# {"責務":"意味ネットワークの活性伝播を実行し、活性の dict を返す","処理":["net・start・steps・decay が揃っているか確認する","spread_activation で活性を計算する","結果を activation キーの dict に包んで返す"],"引数":{"params":"net・start・steps・decay を含む dict"},"戻り値":"{\"activation\": 概念名から活性値への dict}","エラー":"params が dict でない時は TypeError、キー不足や不正値は ValueError"}
def run_semnet_spread(params):
    _require_params(params, ["net", "start", "steps", "decay"])
    activation = spread_activation(
        params["net"], params["start"], params["steps"], params["decay"]
    )
    return {"activation": activation}


# {"責務":"意味ネットワークの活性伝播の上位 k 件を返す","処理":["net・start・steps・decay・k が揃っているか確認する","spread_activation で活性を計算する","top_k で上位 k 件を取り出す","結果を top キーの dict に包んで返す"],"引数":{"params":"net・start・steps・decay・k を含む dict"},"戻り値":"{\"top\": 概念名の list}","エラー":"params が dict でない時は TypeError、キー不足や不正値は ValueError"}
def run_semnet_top(params):
    _require_params(params, ["net", "start", "steps", "decay", "k"])
    activation = spread_activation(
        params["net"], params["start"], params["steps"], params["decay"]
    )
    return {"top": top_k(activation, params["k"])}


# 操作名から実行関数への対応表。呼び出し側はこの表から操作を選ぶ。
OPS = {
    "utility_semnet_spread": run_semnet_spread,
    "utility_semnet_top": run_semnet_top,
}
