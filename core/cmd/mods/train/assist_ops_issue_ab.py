"""Issue #168 追補 (E201) の規則衝突・循環検出と距離重みを assist の操作として公開するモジュール。

OPS の各関数は params (dict) を受け取り、結果の dict を返す。
"""

from issue168_conflicts import find_conflicts, find_cycles, weighted_neighbors


# {"責務":"params が dict であることを確かめる","処理":["dict かどうか判定する"],"引数":{"params":"検査対象の値"},"戻り値":"なし","エラー":"dict でなければ TypeError"}
def _require_dict(params):
    # 操作の入口で型を確かめ、後続のキー参照が安全に動くようにする。
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください。")


# {"責務":"必須キーの値を取り出す","処理":["キーが存在するか確かめる","値を返す"],"引数":{"params":"入力の dict","key":"必須キーの名前"},"戻り値":"キーに対応する値","エラー":"キーがなければ ValueError (日本語)"}
def _require_key(params, key):
    # 欠けたキーは利用者が直せるように、キー名を含むメッセージにする。
    if key not in params:
        raise ValueError(f"必須キー '{key}' がありません。")
    return params[key]


# {"責務":"規則の衝突と循環を検出する操作","処理":["params を検査する","rules を取り出す","衝突の組と循環を求める"],"引数":{"params":"rules ((パターン, 置換語) の対の並び) を含む dict"},"戻り値":"{\"conflicts\": 衝突の list, \"cycles\": 循環の list}","エラー":"params が dict でなければ TypeError、必須キー欠落や形式不正なら ValueError"}
def run_rule_conflicts(params):
    _require_dict(params)
    rules = _require_key(params, "rules")
    return {
        "conflicts": find_conflicts(rules),
        "cycles": find_cycles(rules),
    }


# {"責務":"距離付きの近傍から重みを求める操作","処理":["params を検査する","distances を取り出す","距離の逆数による重みを合計する"],"引数":{"params":"distances ((近傍, 距離) の対の並び) を含む dict"},"戻り値":"{\"weights\": {近傍: 重み} の dict}","エラー":"params が dict でなければ TypeError、必須キー欠落や形式不正なら ValueError"}
def run_weighted_neighbors(params):
    _require_dict(params)
    distances = _require_key(params, "distances")
    return {"weights": weighted_neighbors(distances)}


# 操作名から実装関数への対応表。assist の振り分けはこの表だけを見る。
OPS = {
    "utility_rule_conflicts": run_rule_conflicts,
    "utility_weighted_neighbors": run_weighted_neighbors,
}
