"""層シャード名の生成と、名前の列の連番検査を行う純粋関数を提供するモジュール。

画面・学習本体からは呼び出さず、単体で検査できる処理だけを持つ。
標準ライブラリのみに依存する。
"""

import re


# 層シャード名の接頭辞と、4 桁以上のゼロ埋め連番を表す正規表現
_PREFIX = "layer_"
_NAME_PATTERN = re.compile(r"layer_(\d{4,})")


# layer_shard_name
# {
#   "責務": "0 始まりの層インデックスから、1 始まりの連番の層シャード名を作る。",
#   "処理": "index に 1 を足し、4 桁ゼロ埋めで 'layer_' を前置する。10000 以上は桁数がそのまま伸びる。",
#   "引数": {
#     "index": "0 以上の int の層インデックス。"
#   },
#   "戻り値": {
#     "name": "層シャード名（例: 0 → 'layer_0001'）。"
#   },
#   "副作用": "なし。",
#   "エラー": "index が int でない、bool である、または負数の場合は ValueError。",
#   "補足": "bool は int の部分型だが、層インデックスとしては不正として扱う。"
# }
def layer_shard_name(index: int) -> str:
    # 型と範囲を先に検査する（bool は int の部分型なので個別に弾く）
    if isinstance(index, bool) or not isinstance(index, int):
        raise ValueError("index は int で指定してください。")
    if index < 0:
        raise ValueError("index は 0 以上で指定してください。")
    # 1 始まりに直してから 4 桁以上でゼロ埋めする
    return f"{_PREFIX}{index + 1:04d}"


# check_shard_order
# {
#   "責務": "層シャード名の列が layer_0001 から連番で、重複・欠番・形式違いがないかを確かめる。",
#   "処理": "各名前の形式を検査し、重複、欠番、位置ごとの並びの順に問題を集めて判定する。前段で問題があれば並びの検査は行わない。空の列は問題として扱う。",
#   "引数": {
#     "names": "層シャード名の list（各要素は文字列であることが望ましい）。"
#   },
#   "戻り値": {
#     "ok": "問題が 1 つもなければ True、あれば False。",
#     "errors": "問題点を説明する日本語の短い文の list。問題がなければ空の list。"
#   },
#   "副作用": "なし。names を変更しない。",
#   "エラー": "names が list でない場合は ValueError。名前の不正は例外にせず errors に入れる。",
#   "補足": "正しい列は layer_0001 から 1 ずつ増える名前の並びで、桁数が 10000 以上で伸びる場合も同じ規則で検査する。"
# }
def check_shard_order(names: list[str]) -> dict:
    # 引数の型を先に検査する
    if not isinstance(names, list):
        raise ValueError("names は list で指定してください。")

    errors: list[str] = []

    # 形式の検査: 正規表現に合い、かつ正規のゼロ埋め表記であることを確かめる
    numbers: list[int] = []
    for position, name in enumerate(names, start=1):
        if not isinstance(name, str):
            errors.append(f"{position} 番目の名前が文字列ではありません。")
            continue
        match = _NAME_PATTERN.fullmatch(name)
        if match is None:
            errors.append(f"{position} 番目の名前 '{name}' は layer_0001 形式ではありません。")
            continue
        number = int(match.group(1))
        if layer_shard_name(number - 1) != name:
            # 例: layer_00001 のように正規のゼロ埋めでない表記
            errors.append(f"{position} 番目の名前 '{name}' は layer_0001 形式ではありません。")
            continue
        numbers.append(number)

    # 重複の検査: 文字列の名前が 2 回以上現れたものを報告する
    seen: set[str] = set()
    duplicated: list[str] = []
    for name in names:
        if not isinstance(name, str):
            continue
        if name in seen and name not in duplicated:
            duplicated.append(name)
        seen.add(name)
    for name in duplicated:
        errors.append(f"名前 '{name}' が重複しています。")

    # 欠番の検査: 1 から最大番号までに無い番号を報告する
    if numbers:
        present = set(numbers)
        missing = [n for n in range(1, max(present) + 1) if n not in present]
        if missing:
            shown = ", ".join(layer_shard_name(n - 1) for n in missing)
            errors.append(f"欠番があります: {shown}。")
    else:
        errors.append("層シャード名が 1 つもありません。")

    # 並びの検査: 前段で問題がなければ、位置ごとに layer_0001 から連番かを確かめる
    if not errors:
        for position, name in enumerate(names, start=1):
            expected = layer_shard_name(position - 1)
            if name != expected:
                errors.append(f"{position} 番目は '{expected}' であるべきですが '{name}' です。")
                break

    return {"ok": not errors, "errors": errors}
