# 片手向けの操作の配置（U2802）。操作の一覧（名前と優先度）と利き手から、片手で届きやすい順の名前の列を決める。画面の描画は行わない。
# {"責務":{"module":"操作の検査、優先度順の並べ替え、利き手による反転、名前の列の返却"},
#  "処理":["validate_actions で操作の列と名前・優先度を検査する","sort_by_priority で優先度の高い順に安定ソートする","order_one_hand_actions で利き手が左なら反転して名前の列を返す"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}

# 利き手の既定の値（右と左だけを認める）
HAND_RIGHT = "right"
HAND_LEFT = "left"
HANDEDNESS_VALUES = (HAND_RIGHT, HAND_LEFT)


# {"責務":{"_is_int":"値が整数（真偽値を除く）かどうかを判定する"},
#  "処理":["真偽値は整数として扱わない","int かどうかを返す"],
#  "引数":{"value":"判定する値"},"戻り値":"整数なら True、それ以外は False",
#  "エラー":"なし（判定のみ）"}
def _is_int(value):
    # bool は int の下位型なので、先に除外する
    if isinstance(value, bool):
        return False
    return isinstance(value, int)


# {"責務":{"_validate_actions":"操作の列の各要素（名前と優先度）と、名前の重複を検査する"},
#  "処理":["列が list または tuple かを確かめる","各要素が dict で name と priority を持つかを確かめる","名前が空でない文字列かを確かめる","名前の重複が無いかを確かめる","優先度が 0 以上の整数（真偽値を除く）かを確かめる"],
#  "引数":{"actions":"操作の列"},"戻り値":"なし",
#  "エラー":"条件に合わない場合は ValueError"}
def _validate_actions(actions):
    # 列でない値（文字列や dict など）は並べ替えの対象にできない
    if not isinstance(actions, (list, tuple)):
        raise ValueError("actions は操作の列にしてください")
    seen = set()
    for action in actions:
        if not isinstance(action, dict):
            raise ValueError("各操作は辞書（name と priority）にしてください")
        if "name" not in action or "priority" not in action:
            raise ValueError("各操作には name と priority が必要です")
        name = action["name"]
        # 名前は空でない文字列でなければならない
        if not isinstance(name, str) or name == "":
            raise ValueError("name は空でない文字列にしてください")
        # 同じ名前は二つの操作を区別できないので拒否する
        if name in seen:
            raise ValueError("name が重複しています: " + name)
        seen.add(name)
        priority = action["priority"]
        # 優先度は 0 以上の整数だけを認める（真偽値は整数ではないとみなす）
        if not _is_int(priority) or priority < 0:
            raise ValueError("priority は 0 以上の整数にしてください")


# {"責務":{"_sort_by_priority":"優先度の高い順に並べ替える。同じ優先度は入力の順を保つ"},
#  "処理":["優先度の降順で安定ソートする（Python の sorted は安定）"],
#  "引数":{"actions":"検査済みの操作の列"},"戻り値":"並べ替えた操作の新しい list",
#  "エラー":"なし（検査は呼び出し側で済ませている）"}
def _sort_by_priority(actions):
    # 優先度の負値で並べると、高い優先度が先頭に来る。同順位は元の順のまま残る
    return sorted(actions, key=lambda a: -a["priority"])


# {"責務":{"order_one_hand_actions":"操作の一覧と利き手から、片手で届きやすい順の名前の列を返す"},
#  "処理":["_validate_actions で入力を検査する","利き手が right か left かを確かめる","_sort_by_priority で優先度の高い順に並べる","利き手が left なら並びを反転する","名前だけの列にして返す"],
#  "引数":{"actions":"操作の列。各要素は name（空でない文字列）と priority（0 以上の整数）の辞書",
#          "handedness":"利き手。\"right\" または \"left\""},
#  "戻り値":"名前（文字列）の列。優先度の高い順で、利き手が left なら反転した順",
#  "エラー":"利き手が right/left 以外、name が空・非文字列・重複、priority が整数でない・負・真偽値の場合は ValueError"}
def order_one_hand_actions(actions, handedness):
    _validate_actions(actions)
    # 利き手は right か left だけを認める
    if handedness not in HANDEDNESS_VALUES:
        raise ValueError("handedness は right か left にしてください")
    ordered = _sort_by_priority(actions)
    # 左利きの時は、右端寄りに置く想定で並びを反転する
    if handedness == HAND_LEFT:
        ordered = list(reversed(ordered))
    return [action["name"] for action in ordered]
