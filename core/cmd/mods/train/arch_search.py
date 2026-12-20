# 構造探索の候補（arch 名と設定の組）を列挙する純粋な関数を置く（Issue #144）。
# 判断: 副作用を持たず、学習本体（trainer.py）や画面（serve_main.py）は呼び出さない
# 判断: 候補の順序は arch 名、d_model、n_layer の順の直積とし、同じ入力なら同じ列を返す

from __future__ import annotations

from itertools import product

# {"責務":{"candidates":"arch 名と d_model と n_layer の全組み合わせを、探索の候補の辞書の列として作る"},
#  "処理":["入力の検査を行い、不正なら ValueError を送出する",
#         "arch_names、d_models、n_layers の直積を、arch・d_model・n_layer の順に並べる",
#         "各組を {\"arch\": 名前, \"d_model\": d, \"n_layer\": n} の辞書にして列で返す"],
#  "引数":{"arch_names":"構造の名前の列（空でないこと）",
#         "d_models":"隠れ層の次元の列（空でなく、各要素は 1 以上の整数）",
#         "n_layers":"層数の列（空でなく、各要素は 1 以上の整数）"},
#  "戻り値":"候補の辞書のリスト。件数は arch_names・d_models・n_layers の件数の積と一致する",
#  "副作用":"なし",
#  "エラー":{"ValueError":"arch_names が空、d_models または n_layers が空、または要素が 1 未満の時"},
#  "補足":["入力の列は一度だけ読み、呼び出し側の値は変えない"]}
def candidates(arch_names, d_models, n_layers) -> list[dict]:
    # 入力を一度だけ列にして、空の検査と直積の作成に同じ値を使う
    names = list(arch_names)
    dims = list(d_models)
    layers = list(n_layers)
    if not names:
        raise ValueError("arch_names は 1 件以上必要です")
    if not dims:
        raise ValueError("d_models は 1 件以上必要です")
    if not layers:
        raise ValueError("n_layers は 1 件以上必要です")
    # 各次元の要素は 1 以上でなければ構造を作れないため、先に全件を検査する
    if any(d < 1 for d in dims):
        raise ValueError("d_models の要素は 1 以上にしてください")
    if any(n < 1 for n in layers):
        raise ValueError("n_layers の要素は 1 以上にしてください")
    return [
        {"arch": name, "d_model": d, "n_layer": n}
        for name, d, n in product(names, dims, layers)
    ]
