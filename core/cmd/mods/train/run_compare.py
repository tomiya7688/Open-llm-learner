"""2 つの学習実行の結果を、指定した指標で比べて日本語一文にする純粋関数を提供するモジュール。

学習結果の比較（R14）の中核で、実行 A と実行 B の指標値を比べ、どちらが良いかを説明する。
標準ライブラリのみに依存し、ファイルの読み書きや通信は行わない。
"""


# _check_run
# {
#   "責務": "引数が dict であることを確かめ、違えば TypeError にする。",
#   "処理": "値が dict であるかを調べ、dict でなければ TypeError を送出する。",
#   "引数": {
#     "run": "学習実行の結果を表す値。",
#     "name": "エラーメッセージに出す引数名（例: a, b）。"
#   },
#   "戻り値": "なし。",
#   "フィールド": "なし。",
#   "副作用": "なし。引数を変更しない。",
#   "エラー": "run が dict でない場合に TypeError。",
#   "補足": "中身の指標は見ず、型だけを確かめる。"
# }
def _check_run(run, name):
    # dict 以外は指標を取り出せないので拒否する
    if not isinstance(run, dict):
        raise TypeError(f"{name} は dict で指定してください")


# _get_metric_value
# {
#   "責務": "実行結果から指標の値を取り出し、数値であることを確かめる。",
#   "処理": "指標名が run に無ければ ValueError にする。値が int か float（bool を除く）でなければ TypeError にする。",
#   "引数": {
#     "run": "学習実行の結果の dict。",
#     "metric": "取り出す指標名（例: loss）。",
#     "name": "エラーメッセージに出す実行名（例: A, B）。"
#   },
#   "戻り値": "指標の値（int または float）。",
#   "フィールド": "なし。",
#   "副作用": "なし。",
#   "エラー": "指標が無い場合は ValueError。値が数値でない場合は TypeError。",
#   "補足": "bool は数値として扱わない。True を 1 とみなして比べると誤った結論になるため。"
# }
def _get_metric_value(run, metric, name):
    # 指標が無い実行は比べられないので ValueError にする
    if metric not in run:
        raise ValueError(f"実行 {name} に指標 {metric} がありません")
    value = run[metric]
    # bool は int の一種だが、指標値としては扱わないので拒否する
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"実行 {name} の指標 {metric} は数値で指定してください")
    return value


# compare_runs
# {
#   "責務": "2 つの学習実行の指標を比べ、どちらが良いかを日本語一文で返す。",
#   "処理": "両方が dict か確かめ、両方から指標の値を取り出して数値か確かめる。同じ値なら「差はありません。」を返す。違えば lower_is_better に従って小さい方（または大きい方）を良い結果とし、値と結論を一文にする。",
#   "引数": {
#     "a": "実行 A の結果の dict。",
#     "b": "実行 B の結果の dict。",
#     "metric": "比べる指標名（例: loss）。",
#     "lower_is_better": "True なら値が小さい方が良い（loss など）、False なら大きい方が良い（accuracy など）。"
#   },
#   "戻り値": "比較結果の日本語一文（str）。",
#   "フィールド": "なし。",
#   "副作用": "なし。引数を変更しない。",
#   "エラー": "a または b が dict でない場合は TypeError。指標が無い場合は ValueError。指標の値が数値でない場合は TypeError。",
#   "補足": "値の表示は str() の結果をそのまま使う。例: 「実行 A の loss は 0.42、実行 B は 0.51 で、A の方が良い結果です。」"
# }
def compare_runs(a, b, metric, lower_is_better):
    # 両方の実行が dict であることを先に確かめる
    _check_run(a, "a")
    _check_run(b, "b")
    # 両方の指標値を取り出し、数値であることを確かめる
    value_a = _get_metric_value(a, metric, "A")
    value_b = _get_metric_value(b, metric, "B")
    # 同じ値なら、どちらが良いとも言えない
    if value_a == value_b:
        return "差はありません。"
    # lower_is_better に従って、良い方を決める
    if lower_is_better:
        a_is_better = value_a < value_b
    else:
        a_is_better = value_a > value_b
    winner = "A" if a_is_better else "B"
    return (
        f"実行 A の {metric} は {value_a}、実行 B は {value_b} で、"
        f"{winner} の方が良い結果です。"
    )
