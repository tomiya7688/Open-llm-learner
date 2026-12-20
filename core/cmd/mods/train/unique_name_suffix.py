"""既存の名前と重ならない名前を作る純粋関数を置く。

設計書: docs/design/user-utilities-18.md の R33 節。
副作用はなく、入力の existing は変更しない。
"""


# {"責務": "既存の名前と重ならない名前を、名前 (2)、名前 (3) の形で作る", "処理": "base が既存に無ければそのまま返し、有れば (2) から順に、既存に無い最初の連番を付けて返す", "引数": "base: str、空でない名前。existing: set または frozenset の str、既存の名前の集合（変更しない）", "戻り値": "str。既存と重ならない名前", "エラー": "base が空なら ValueError、base が str 以外・existing が set/frozenset 以外・existing の要素が str 以外なら TypeError", "補足": "連番は 2 から始め、途中の番号が既存に無くても前から埋める（例: a と a (3) が有れば a (2)）"}
def make_unique_name(base, existing):
    # 型を先に確かめ、誤った入力で後段の処理が壊れないようにする。
    if not isinstance(base, str):
        raise TypeError("base は str で指定してください")
    if not isinstance(existing, (set, frozenset)):
        raise TypeError("existing は set または frozenset で指定してください")
    for item in existing:
        if not isinstance(item, str):
            raise TypeError("existing の要素は str で指定してください")
    if base == "":
        raise ValueError("base は空でない文字列で指定してください")

    # base が既存に無ければ、そのまま使える。
    if base not in existing:
        return base

    # 2 から順に試し、既存に無い最初の連番を採用する。
    number = 2
    while True:
        candidate = f"{base} ({number})"
        if candidate not in existing:
            return candidate
        number += 1
