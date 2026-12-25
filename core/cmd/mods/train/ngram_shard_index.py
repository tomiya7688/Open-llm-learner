"""Issue #163 のメモリ上の分割索引を作る純粋関数群。

索引はキーの昇順リストと、キーから ID 列への辞書で表します。
検索はキーの列に対する二分探索で行い、ファイルの入出力は行いません。
"""

import bisect


def _is_int(value):
    # 戻り値: bool を除く int 型なら True
    return isinstance(value, int) and not isinstance(value, bool)


# {"責務":"(キー, ID) の並びから分割索引を作る","処理":["entries がリストか確認する","各要素が2つの組で、キーが str、ID が int か確認する","キーごとに ID を追加して分割辞書を作る","キーを昇順に並べて keys に入れる"],"引数":{"entries":"(キー文字列, ID整数) の組のリスト"},"戻り値":"{\"keys\": 昇順のキーのリスト, \"shards\": キーから ID のリストへの辞書} の dict","エラー":"entries がリストでない、要素が組でない、キーが str でない、ID が int でない場合は ValueError"}
def build_index(entries):
    # 入力がリストでなければ要素を順に検査できない
    if not isinstance(entries, list):
        raise ValueError("entries はリストで指定してください。")
    shards = {}
    for position, item in enumerate(entries):
        # 各要素は (キー, ID) の2要素の組である必要がある
        if not isinstance(item, (tuple, list)) or len(item) != 2:
            raise ValueError(f"entries の {position} 番目は (キー, ID) の組ではありません。")
        key, entry_id = item
        if not isinstance(key, str):
            raise ValueError(f"entries の {position} 番目のキーは文字列で指定してください。")
        if not _is_int(entry_id):
            raise ValueError(f"entries の {position} 番目の ID は整数で指定してください。")
        # 同じキーは ID の列に追加し、登場順を保つ
        shards.setdefault(key, []).append(entry_id)
    # 検索用に、キーを昇順に並べた列を別に持つ
    return {"keys": sorted(shards), "shards": shards}


# {"責務":"キーに対応する ID 列を二分探索で取り出す","処理":["索引が辞書か確認する","キーが str か確認する","keys に対して bisect_left で位置を求める","位置が範囲内かつキーが一致すれば ID 列の複製を返す"],"引数":{"index":"build_index が返した分割索引","key":"検索するキー文字列"},"戻り値":"キーに対応する ID のリスト。無ければ空リスト","エラー":"index が索引の形でない場合、またはキーが str でない場合は ValueError"}
def lookup(index, key):
    # 索引の形が違えば二分探索の前提が崩れるため拒否する
    if not isinstance(index, dict) or "keys" not in index or "shards" not in index:
        raise ValueError("index は build_index が返した索引で指定してください。")
    if not isinstance(key, str):
        raise ValueError("key は文字列で指定してください。")
    keys = index["keys"]
    position = bisect.bisect_left(keys, key)
    # 位置が末尾を超える、または一致しない場合は存在しないキー
    if position >= len(keys) or keys[position] != key:
        return []
    # 呼び出し側が索引の内部リストを書き換えないように複製を返す
    return list(index["shards"][key])
