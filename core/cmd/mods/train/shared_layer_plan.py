# 重み共有の層計画を作る純粋な関数を提供するモジュール。
# 画面や学習本体には接続せず、標準ライブラリだけで動く。

# {
#   "責務": { "plan_shared_layers": "総層数と共有ブロック数から、各層が使う共有ブロック番号の列を作る" },
#   "処理": [
#     "n_layer と n_unique の型と値を検証する",
#     "n_unique が n_layer を超えないことを確認する",
#     "0 から n_layer-1 の各層番号を n_unique で割った余りを求める",
#     "余りの列をリストとして返す"
#   ],
#   "引数": {
#     "n_layer": "総層数（1 以上の int）",
#     "n_unique": "共有ブロックの数（1 以上 n_layer 以下の int）"
#   },
#   "戻り値": { "plan": "長さ n_layer のリスト。各要素は 0 から n_unique-1 の共有ブロック番号" },
#   "副作用": {},
#   "エラー": {
#     "ValueError": "n_layer または n_unique が int でない、bool である、1 未満である、または n_unique が n_layer を超える"
#   },
#   "補足": [
#     "割り付けは先頭から順に循環する。例: n_layer=6, n_unique=2 のとき [0, 1, 0, 1, 0, 1]",
#     "n_unique == n_layer のときは各層が専用のブロックを持つ"
#   ]
# }
def plan_shared_layers(n_layer: int, n_unique: int) -> list[int]:
    # bool は int の派生型なので、型の判定では明示的に除外する
    if isinstance(n_layer, bool) or not isinstance(n_layer, int):
        raise ValueError("n_layer は int で指定してください")
    if isinstance(n_unique, bool) or not isinstance(n_unique, int):
        raise ValueError("n_unique は int で指定してください")
    # 層数と共有ブロック数は 1 以上でなければ計画が成り立たない
    if n_layer < 1:
        raise ValueError("n_layer は 1 以上で指定してください")
    if n_unique < 1:
        raise ValueError("n_unique は 1 以上で指定してください")
    # 共有ブロックが層数より多いと、使われないブロックが出るため不正とする
    if n_unique > n_layer:
        raise ValueError("n_unique は n_layer 以下で指定してください")
    # 先頭の層から順に、共有ブロック番号を循環させて割り付ける
    return [i % n_unique for i in range(n_layer)]
