"""Issue #165 の組み合わせ探索を配信 op として並べるモジュールです。

各 op は issue165_combo の純粋関数を呼び、入力の形を検査してから結果を辞書で返します。
学習の実行や状態の変更は行いません。
"""

import issue165_combo

# 配信 op の一覧です。キーは op 名、値は params を受け取る関数です。
OPS = {}


# {"責務":"入力が辞書か確かめる","処理":["params が dict かを確かめる","dict でなければ TypeError を出す"],"引数":{"params":"op への入力"},"戻り値":"なし","エラー":"params が辞書でない時は TypeError"}
def _check_params(params):
    if not isinstance(params, dict):
        raise TypeError("params は辞書で指定してください")


# {"責務":"入力の辞書から必須の項目を取り出す","処理":["キーが無ければ日本語の ValueError を出す","あれば値を返す"],"引数":{"params":"入力の辞書","key":"必要な項目名"},"戻り値":"項目の値","エラー":"項目が無い時は ValueError"}
def _require(params, key):
    if key not in params:
        raise ValueError("必要な項目がありません: " + key)
    return params[key]


# {"責務":"選択肢から組み合わせの一覧を作る配信 op","処理":["params が辞書かを確かめる","options を取り出す","issue165_combo.grid で組み合わせを作る","configs と件数を辞書で返す"],"引数":{"params":"options を持つ辞書"},"戻り値":"configs と count を持つ辞書","エラー":"params が辞書でない時は TypeError、options が無い・不正な時は ValueError"}
def run_grid(params):
    _check_params(params)
    options = _require(params, "options")
    configs = issue165_combo.grid(options)
    return {"configs": configs, "count": len(configs)}


# {"責務":"結果のスコア上位を選ぶ配信 op","処理":["params が辞書かを確かめる","results・k・direction を取り出す","issue165_combo.select_top で上位を選ぶ","top を辞書で返す"],"引数":{"params":"results・k・direction を持つ辞書"},"戻り値":"top を持つ辞書","エラー":"params が辞書でない時は TypeError、項目が無い・不正な時は ValueError"}
def run_combo_top(params):
    _check_params(params)
    results = _require(params, "results")
    k = _require(params, "k")
    direction = _require(params, "direction")
    top = issue165_combo.select_top(results, k, direction)
    return {"top": top}


OPS["utility_grid"] = run_grid
OPS["utility_combo_top"] = run_combo_top
