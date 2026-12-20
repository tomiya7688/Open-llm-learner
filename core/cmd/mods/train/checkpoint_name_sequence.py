"""チェックポイントの連番名を決める純粋関数を置くモジュール。

設計書 docs/design/user-utilities-18.md の R19 に対応する。
入出力以外の副作用は持たない。
"""

import re

# 連番の桁数と、名前の先頭に置く接頭辞。
_PREFIX = "ckpt-"
_DIGITS = 4
_MAX_NUMBER = 9999

# 接頭辞の後に 4 桁の数字が続き、その直後が数字でないものを拾う正規表現。
# [0-9] を使い、全角数字など他の Unicode の数字は含めない。
_PATTERN = re.compile(r"^ckpt-([0-9]{4})(?![0-9])")


# {"責務": "既存のファイル名から次の連番のチェックポイント名（ckpt-0001 形式）を決める", "処理": "ckpt- と 4 桁の数字で始まる名前だけを数え、最大の番号 + 1 を 4 桁の名前にする。該当が無ければ ckpt-0001 を返す。入力は変更しない", "引数": "existing_names: list または tuple of str。既存のファイル名の並び", "戻り値": "str。次の連番のチェックポイント名（例: ckpt-0003）", "エラー": "existing_names が list / tuple でない、または要素が str でない時は TypeError。次の番号が 9999 を超える時は ValueError", "補足": "ckpt-0003.pt のように接頭辞と 4 桁の後に別の文字が続く名前も 3 として数える。ckpt-00012 のように 5 桁以上は数えない"}
def next_checkpoint_name(existing_names):
    # 引数の型を先に確かめる。文字列を渡された場合は要素ごとに見ると誤るため、そのまま拒否する。
    if not isinstance(existing_names, (list, tuple)):
        raise TypeError("existing_names は list または tuple である必要があります")

    # 数えた番号の最大値。該当が無ければ 0 のままにする。
    largest = 0
    for name in existing_names:
        if not isinstance(name, str):
            raise TypeError("existing_names の要素は str である必要があります")
        match = _PATTERN.match(name)
        if match is None:
            # 接頭辞と 4 桁の数字で始まらない名前は連番の対象外。
            continue
        number = int(match.group(1))
        if number > largest:
            largest = number

    # 次の番号を求め、4 桁に収まらない時は止める。
    next_number = largest + 1
    if next_number > _MAX_NUMBER:
        raise ValueError(
            f"連番が {_MAX_NUMBER} を超えるため、次のチェックポイント名を作れません"
        )
    return f"{_PREFIX}{next_number:0{_DIGITS}d}"
