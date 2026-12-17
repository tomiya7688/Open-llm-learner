# neo_series_check.py: 評価の系列が基準を含み、値が有限の数で、どの系列も空でないかを確かめる。純粋関数のみで、ファイルや評価の実行は行わない。
# 判断: 入力の型（series が dict か、系列の値が list か、baseline が str か）の違いは TypeError、baseline が空の文字列は ValueError とする。値の中身の不備（数でない要素、非有限の数、空の系列名、基準の欠落、空の系列）は例外にせず problems に説明を入れる。


import math
from typing import Any


# {"責務": "評価の系列の欠け・不備を確かめ、問題の説明の一覧を返す",
#  "処理": ["series が dict、baseline が空でない str であることを確かめる", "基準の系列が含まれるかを確かめる", "各系列が list で、空でないことを確かめる", "各要素が有限の数かを確かめ、問題は説明文にする", "問題の一覧が空なら ok にして返す"],
#  "引数": {"series": "キーが系列名（str）、値が有限の数のリスト", "baseline": "基準の系列名（空でない str）"},
#  "戻り値": {"ok": "問題が無ければ True", "problems": "問題の説明の str の list。無ければ空の list"},
#  "エラー": {"TypeError": "series が dict でない、系列名が str でない、系列の値が list でない、baseline が str でない", "ValueError": "baseline が空"}}
def check_series(series: dict, baseline: str) -> dict[str, Any]:
    # 入力の型と基準名を確かめる
    if not isinstance(series, dict):
        raise TypeError("series は dict である必要があります")
    if not isinstance(baseline, str):
        raise TypeError("baseline は str である必要があります")
    if baseline.strip() == "":
        raise ValueError("baseline が空です")

    problems = []

    # 基準の系列が含まれるかを確かめる
    if baseline not in series:
        problems.append(f"基準の系列 {baseline!r} がありません")

    for name, values in series.items():
        # 系列名と値の入れ物の型を確かめる
        if not isinstance(name, str):
            raise TypeError("系列名は str である必要があります")
        if not isinstance(values, list):
            raise TypeError(f"系列 {name!r} の値は list である必要があります")
        if name.strip() == "":
            problems.append("系列名が空です")
            continue
        if len(values) == 0:
            problems.append(f"系列 {name!r} が空です")
            continue

        # 各要素が有限の数であることを確かめる（bool は数として扱わない）
        for index, value in enumerate(values):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                problems.append(f"系列 {name!r} の {index} 番目が数ではありません")
            elif not math.isfinite(value):
                problems.append(f"系列 {name!r} の {index} 番目が有限の数ではありません")

    return {"ok": len(problems) == 0, "problems": problems}
