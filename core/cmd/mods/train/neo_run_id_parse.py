# 判断: 純粋関数。副作用なし。
import re

# 実行名の形（run- の後に数字 1〜9 桁）を表す正規表現。数字は 0〜9 の ASCII に限る
_RUN_ID_PATTERN = re.compile(r"run-([0-9]{1,9})")


# {"責務": "実行名から実行番号の整数を取り出す", "処理": "name が run-（数字 1〜9 桁）の形に全体一致するなら、数字部分を int にして返す", "引数": {"name": "実行名（str）。例: run-0012"}, "戻り値": "実行番号の int", "エラー": {"TypeError": "name が str でない", "ValueError": "name が run-（数字 1〜9 桁）の形でない"}}
def neo_run_id_parse(name: str) -> int:
    # 型を先に確認する
    if not isinstance(name, str):
        raise TypeError("name は str で指定してください")
    # 全体一致で形を確かめる（末尾の改行などを許さない）
    match = _RUN_ID_PATTERN.fullmatch(name)
    if match is None:
        raise ValueError("name は run-（数字 1〜9 桁）の形である必要があります")
    # 数字部分を整数にして返す
    return int(match.group(1))
