# 判断: 要素の非 str は TypeError、形の違う名前・重複名は ValueError、保持数が名前数以下なら空リストを返す。
"""古いチェックポイント名から削除対象を選ぶ純粋関数。"""

import re

# step-00000100 の形（step- の後に 8 桁の ASCII 数字）
_NAME_PATTERN = re.compile(r"step-([0-9]{8})")


# {
#   "責務": "保持数を超える古いチェックポイント名を、削除すべき順（歩数の昇順）で返す",
#   "処理": "各名前の歩数を取り出して重複を検査し、歩数の昇順に並べ、先頭から（名前数 - 保持数）個を返す",
#   "引数": {
#     "names": "step-00000100 の形の名前の list",
#     "keep": "残す個数（int、1 以上、bool 不可）"
#   },
#   "戻り値": "削除すべき名前の list（歩数の昇順、該当が無ければ空 list）",
#   "エラー": {
#     "TypeError": "names が list でない、要素が str でない、keep が int でない（bool を含む）",
#     "ValueError": "keep が 1 未満、名前の形が違う、同じ歩数の名前が重複している"
#   },
#   "補足": "入力の list は変更しない"
# }
def names_to_delete(names: list, keep: int) -> list:
    # 引数の型を先に検査する
    if not isinstance(names, list):
        raise TypeError("names は list である必要があります")
    if isinstance(keep, bool) or not isinstance(keep, int):
        raise TypeError("keep は int である必要があります")
    if keep < 1:
        raise ValueError("keep は 1 以上である必要があります")

    # 各名前を（歩数, 名前）に変換する
    pairs = []
    for name in names:
        if not isinstance(name, str):
            raise TypeError("names の要素は str である必要があります")
        match = _NAME_PATTERN.fullmatch(name)
        if match is None:
            raise ValueError(f"名前の形が違います: {name!r}")
        pairs.append((int(match.group(1)), name))

    # 同じ歩数が2回現れたら曖昧なので拒否する
    steps = [step for step, _ in pairs]
    if len(set(steps)) != len(steps):
        raise ValueError("同じ歩数の名前が重複しています")

    # 歩数の昇順に並べ、保持数を超える先頭（最も古い）分を返す
    pairs.sort(key=lambda pair: pair[0])
    excess = len(pairs) - keep
    if excess <= 0:
        return []
    return [name for _, name in pairs[:excess]]
