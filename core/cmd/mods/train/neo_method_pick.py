# 判断: 同点は先頭の候補を採用する。仕様どおり、不正な要素（dict でない、name が空でない str でない、score が有限の数でない）はすべて型違いも含めて ValueError とし、candidates が list でない場合のみ TypeError とする。
import math


# {"責務": "候補の中から最もスコアの高い手法名を選ぶ", "処理": "各候補の score を比べ、最大の name を返す。同点の場合は先頭の候補を返す", "引数": {"candidates": "各要素が name（空でない str）と score（有限の数）を持つ dict のリスト"}, "戻り値": "選ばれた手法の name", "エラー": {"TypeError": "candidates が list でない", "ValueError": "candidates が空、または要素の形式や値が不正である"}}
def pick_method(candidates: list) -> str:
    # 型を確認する
    if not isinstance(candidates, list):
        raise TypeError("candidates は list で指定してください")
    if not candidates:
        raise ValueError("candidates が空です")
    best_name = None
    best_score = None
    for index, item in enumerate(candidates):
        name, score = _read_candidate(item, index)
        # 厳密に大きい場合だけ入れ替えるため、同点は先頭が残る
        if best_score is None or score > best_score:
            best_name = name
            best_score = score
    return best_name


# {"責務": "候補 1 件から name と score を取り出して検査する", "処理": "dict であること、name が空でない str であること、score が有限の数であることを確認して返す", "引数": {"item": "候補の要素", "index": "候補の位置（エラー文に使う 0 始まりの番号）"}, "戻り値": "name と score の組", "エラー": {"ValueError": "要素が dict でない、name や score が不正である"}}
def _read_candidate(item, index: int):
    # 要素は dict である必要がある
    if not isinstance(item, dict):
        raise ValueError(f"{index} 番目の候補は dict で指定してください")
    name = item.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValueError(f"{index} 番目の候補の name は空でない str で指定してください")
    score = item.get("score")
    # bool は数値として扱わない
    if isinstance(score, bool) or not isinstance(score, (int, float)):
        raise ValueError(f"{index} 番目の候補の score は数値で指定してください")
    if isinstance(score, float) and not math.isfinite(score):
        raise ValueError(f"{index} 番目の候補の score は有限な値である必要があります")
    return name, score
