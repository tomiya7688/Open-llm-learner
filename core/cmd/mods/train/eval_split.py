"""固定シードで評価側と学習側に行を分割する純粋関数を提供するモジュール。

設計書 17.10（R10）に対応する。画面・学習本体からは呼び出さず、単体で検査できる分割だけを持つ。
標準ライブラリ（random・math）のみに依存する。
"""

import math
import random


# split_eval_fixed_seed
# {
#   "責務": "行の列を、固定シードの乱数で評価側と学習側の二つに分割する。",
#   "処理": "行の番号 0..len-1 を random.Random(seed) でシャッフルし、先頭 n 件（n = round(len * ratio)、最低 0）を評価側、残りを学習側とする。両側とも元の入力順に並べ直して返す。",
#   "引数": {
#     "lines": "分割対象の行の列（list[str]）。空でもよい。",
#     "ratio": "評価側の割合（0 以上 1 未満の float）。",
#     "seed": "乱数の種（int。bool は不可）。"
#   },
#   "戻り値": "(学習側の行のリスト, 評価側の行のリスト) のタプル。既存の分割関数（dataset_split）と同じく学習側を先頭に置く。",
#   "フィールド": "なし（関数のみ）。",
#   "副作用": "なし。引数の lines を変更しない。新しいリストを返す。",
#   "エラー": "lines が list でない、または要素が str でない場合は TypeError。ratio が数でない、bool、NaN、無限大、0 未満、1 以上の場合は ValueError（数でない場合は TypeError）。seed が int でない、または bool の場合は TypeError。",
#   "補足": "同じ入力と seed なら常に同じ結果になる。round は組み込みの round（偶数丸め）を使う。"
# }
def split_eval_fixed_seed(lines: list[str], ratio: float, seed: int) -> tuple[list[str], list[str]]:
    # 型の検査を先に行い、不正な値は分割に入れない。
    if not isinstance(lines, list):
        raise TypeError("lines は list[str] で指定してください")
    for line in lines:
        if not isinstance(line, str):
            raise TypeError("lines の要素は str で指定してください")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed は int で指定してください")
    if isinstance(ratio, bool) or not isinstance(ratio, (int, float)):
        raise TypeError("ratio は数で指定してください")

    # 割合は 0 以上 1 未満だけを受け付ける（1 と NaN・無限大は不正）。
    if not math.isfinite(ratio) or ratio < 0 or ratio >= 1:
        raise ValueError("ratio は 0 以上 1 未満で指定してください")

    # 評価側の件数を求める。空の入力や小さい割合では 0 件になりうる。
    total = len(lines)
    eval_count = max(0, round(total * ratio))

    # 行の番号を固定シードでシャッフルし、先頭を評価側とする。
    indices = list(range(total))
    random.Random(seed).shuffle(indices)
    eval_indices = set(indices[:eval_count])

    # 両側とも元の入力順に並べ直して返す。
    eval_lines = [lines[i] for i in range(total) if i in eval_indices]
    train_lines = [lines[i] for i in range(total) if i not in eval_indices]
    return train_lines, eval_lines
