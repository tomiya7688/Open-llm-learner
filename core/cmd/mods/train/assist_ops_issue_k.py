"""Issue #168 のルールモデルを assist の操作として公開するモジュール。

OPS の各関数は params (dict) を受け取り、結果の dict を返す。
"""

from issue168_rules import apply_rules, local_context_counts, most_likely_next


# {"責務":"params が dict であることを確かめる","処理":["dict かどうか判定する"],"引数":{"params":"検査対象の値"},"戻り値":"なし","エラー":"dict でなければ TypeError"}
def _require_dict(params):
    # 操作の入口で型を確かめ、後続の キー参照 が安全に動くようにする。
    if not isinstance(params, dict):
        raise TypeError("params は dict で指定してください。")


# {"責務":"必須キーの値を取り出す","処理":["キーが存在するか確かめる","値を返す"],"引数":{"params":"入力の dict","key":"必須キーの名前"},"戻り値":"キーに対応する値","エラー":"キーがなければ ValueError (日本語)"}
def _require_key(params, key):
    # 欠けたキーは利用者が直せるように、キー名を含むメッセージにする。
    if key not in params:
        raise ValueError(f"必須キー '{key}' がありません。")
    return params[key]


# {"責務":"規則を入力トークン列に適用する操作","処理":["params を検査する","tokens と rules を取り出す","apply_rules で置換する"],"引数":{"params":"tokens (list[str]) と rules (2要素対のリスト) を含む dict"},"戻り値":"{\"tokens\": 置換後のトークン列}","エラー":"params が dict でなければ TypeError、必須キー欠落や形式不正なら ValueError"}
def run_apply_rules(params):
    _require_dict(params)
    tokens = _require_key(params, "tokens")
    rules = _require_key(params, "rules")
    return {"tokens": apply_rules(tokens, rules)}


# {"責務":"指定トークンの次に来やすい語を局所文脈から返す操作","処理":["params を検査する","tokens と token と radius (既定 1) を取り出す","局所文脈の集計を作り最頻の近傍を選ぶ"],"引数":{"params":"tokens、token、任意の radius (既定 1) を含む dict"},"戻り値":"{\"next\": 次に来やすい語 または None}","エラー":"params が dict でなければ TypeError、必須キー欠落や形式不正なら ValueError"}
def run_local_next(params):
    _require_dict(params)
    tokens = _require_key(params, "tokens")
    token = _require_key(params, "token")
    # radius は省略可能で、省略時は隣接 1 語のみを見る。
    radius = params.get("radius", 1)
    counts = local_context_counts(tokens, radius)
    return {"next": most_likely_next(counts, token)}


# 操作名から実装関数への対応表。assist の振り分けはこの表だけを見る。
OPS = {
    "utility_apply_rules": run_apply_rules,
    "utility_local_next": run_local_next,
}
