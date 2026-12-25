"""Issue #150 の補助操作（utility_propagate / utility_recompute_count）。

パラメータは辞書で受け取り、issue150_propagate の純関数に委譲する。
"""

from issue150_propagate import propagate, recomputed_count


# {"責務":"パラメータ辞書から必須キーの値を取り出す","処理":["params が辞書か確認する","キーが無ければ日本語のエラーにする"],"引数":{"params":"操作のパラメータ辞書","key":"取り出すキー名"},"戻り値":"キーに対応する値","エラー":"params が辞書でなければ TypeError、キーが無ければ ValueError"}
def _require(params, key):
    # 必須キーの存在を確かめて値を返す
    if not isinstance(params, dict):
        raise TypeError("params は辞書で指定してください")
    if key not in params:
        raise ValueError(f"必須キーがありません: {key}")
    return params[key]


# {"責務":"局所伝播を実行し、新しい値の辞書を返す","処理":["net・values・changed を必須キーとして取り出す","delta（省略時は空）を取り出す","fn は上流の値の合計と delta[ノード]（既定0）を返す関数とする","propagate に委譲する"],"引数":{"params":"net・values・changed を含み、delta を任意で含む辞書"},"戻り値":"{\"values\": 再計算後の値の辞書} の形式の辞書","エラー":"params が辞書でなければ TypeError、必須キーが無い場合は ValueError"}
def run_propagate(params):
    net = _require(params, "net")
    values = _require(params, "values")
    changed = _require(params, "changed")
    delta = params.get("delta") or {}
    if not isinstance(delta, dict):
        raise TypeError("delta は辞書で指定してください")

    def fn(node, up_values):
        # 上流の値の合計に、ノードごとの補正値を足す
        return sum(up_values.values()) + delta.get(node, 0)

    return {"values": propagate(net, values, changed, fn)}


# {"責務":"変化により再計算されるノード数を返す","処理":["net と changed を必須キーとして取り出す","recomputed_count に委譲する"],"引数":{"params":"net・changed を含む辞書"},"戻り値":"{\"count\": 再計算ノード数} の形式の辞書","エラー":"params が辞書でなければ TypeError、必須キーが無い場合は ValueError"}
def run_recompute_count(params):
    net = _require(params, "net")
    changed = _require(params, "changed")
    return {"count": recomputed_count(net, changed)}


# 操作名から実行関数への対応表
OPS = {
    "utility_propagate": run_propagate,
    "utility_recompute_count": run_recompute_count,
}
