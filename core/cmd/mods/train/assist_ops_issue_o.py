"""Issue #143 の比較指標を呼び出す utility 操作の入口。

操作名から、対応する指標関数を呼び出す薄い層です。入力の検査もここで行います。
"""

from issue143_compare import forgetting, paired_win_rate

# {"責務":"操作 dict が dict であり、必要なキーをすべて持つことを確認する","処理":["params が dict かを確認し、違えば TypeError を送出する","必要なキーのうち欠けているものを集める","欠けたキーがあれば日本語の ValueError を送出する"],"引数":{"params":"操作への入力 dict","keys":"必須キーの一覧"},"戻り値":"None","エラー":"params が dict でない時は TypeError、キーが欠けている時は ValueError を送出する"}
def _require_keys(params, keys):
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください。")
    missing = [k for k in keys if k not in params]
    if missing:
        raise ValueError("必須キーがありません: " + ", ".join(missing))


# {"責務":"A と B の対応する評価値から勝率を求める utility 操作","処理":["params に a_scores と b_scores があるかを確認する","paired_win_rate で勝敗と勝率を計算する","結果を result キーの dict で返す"],"引数":{"params":"a_scores と b_scores を持つ dict"},"戻り値":"{\"result\": paired_win_rate の戻り値}","エラー":"params が dict でない時は TypeError、キーが欠けている時や値が不正な時は ValueError を送出する"}
def run_paired_win(params):
    _require_keys(params, ["a_scores", "b_scores"])
    return {"result": paired_win_rate(params["a_scores"], params["b_scores"])}


# {"責務":"学習前後の性能から忘却量の平均を求める utility 操作","処理":["params に before と after があるかを確認する","forgetting で忘却量の平均を計算する","結果を forgetting キーの dict で返す"],"引数":{"params":"before と after を持つ dict"},"戻り値":"{\"forgetting\": forgetting の戻り値}","エラー":"params が dict でない時は TypeError、キーが欠けている時や値が不正な時は ValueError を送出する"}
def run_forgetting(params):
    _require_keys(params, ["before", "after"])
    return {"forgetting": forgetting(params["before"], params["after"])}


# 操作名から実行関数への対応表。呼び出し側は名前でこの表を引く。
OPS = {
    "utility_paired_win": run_paired_win,
    "utility_forgetting": run_forgetting,
}
