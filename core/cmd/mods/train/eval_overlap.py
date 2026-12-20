"""学習データの汚染（評価データとの重複）を検査する純粋関数を提供するモジュール。

学習データと同じ行が評価データに含まれると、評価の点数が過大になる。
この検査は、評価データのうち学習データと完全に一致する行の番号を返す。
標準ライブラリのみに依存し、ファイルの読み書きや通信は行わない。
"""


# _check_lines
# {
#   "責務": "引数が list[str] であることを確かめ、違えば TypeError にする。",
#   "処理": "引数が list であり、その全要素が str であることを確かめる。",
#   "引数": {
#     "lines": "検査対象の値。",
#     "name": "エラーメッセージに出す引数名（例: train_lines）。"
#   },
#   "戻り値": "なし。",
#   "フィールド": "なし。",
#   "副作用": "なし。引数を変更しない。",
#   "エラー": "lines が list でない、または要素に str 以外が含まれる場合は TypeError。",
#   "補足": "文字列の中身は見ず、型だけを確かめる。"
# }
def _check_lines(lines, name):
    # list 以外（tuple や str も含む）は、行の並びとして扱わずに拒否する
    if not isinstance(lines, list):
        raise TypeError(f"{name} は list[str] で指定してください")
    # 要素が文字列でない場合は比較できないので拒否する
    for index, line in enumerate(lines):
        if not isinstance(line, str):
            raise TypeError(f"{name}[{index}] は str で指定してください")


# find_eval_overlap
# {
#   "責務": "評価データの行のうち、学習データのいずれかの行と完全に一致するものの行番号を返す。",
#   "処理": "両方の引数の型を確かめ、学習データの行を前後の空白を除いて集合にする。評価データを入力順に見て、前後の空白を除いた値が空でなく集合に含まれるものの番号を集める。",
#   "引数": {
#     "train_lines": "学習データの行の list[str]。",
#     "eval_lines": "評価データの行の list[str]。"
#   },
#   "戻り値": "学習データと一致する評価データの行番号（0 始まり、入力順）の list[int]。一致が無ければ空の list。",
#   "フィールド": "なし。",
#   "副作用": "なし。引数を変更しない。",
#   "エラー": "train_lines または eval_lines が list[str] でない場合は TypeError。",
#   "補足": "空行（空白のみの行を含む）は比較しない。大文字小文字や内部の空白は区別する。"
# }
def find_eval_overlap(train_lines: list[str], eval_lines: list[str]) -> list[int]:
    _check_lines(train_lines, "train_lines")
    _check_lines(eval_lines, "eval_lines")

    # 学習データの行を前後の空白を除いて集合にする（空行は比較対象にしない）
    train_set = {line.strip() for line in train_lines if line.strip()}

    # 評価データを入力順に見て、学習データと一致する行の番号を集める
    overlap = []
    for index, line in enumerate(eval_lines):
        stripped = line.strip()
        # 空行は比較しない
        if stripped and stripped in train_set:
            overlap.append(index)
    return overlap
