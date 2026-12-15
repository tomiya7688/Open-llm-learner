# チェックポイントの保持数と容量の上限（U3713）。どれを消すかを決める純粋な関数のみで、ファイルの削除や通信はしない。


# {"責務":{"_check_limit":"上限の値が 0 以上の int であることを確かめる"},
#  "処理":["値が bool でないか確かめる","値が int か確かめる","値が 0 以上か確かめる"],
#  "引数":{"value":"確かめる上限の値","label":"エラー文に出す項目名"},"戻り値":{"value":"確かめた上限の値"},
#  "副作用":{"対象":"なし"},"エラー":{"ValueError":"int でない、bool、または負の値"}}
def _check_limit(value, label):
    # bool は int の一種だが、上限としては受け付けない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{label} は int である必要があります")
    # 上限は負にできない
    if value < 0:
        raise ValueError(f"{label} は 0 以上である必要があります")
    return value


# {"責務":{"_check_checkpoint":"チェックポイントの 1 件が name・step・bytes を持つ正しい形か確かめる"},
#  "処理":["dict か確かめる","name が空でない str か確かめる","step が int（bool 以外）か確かめる","bytes が 0 以上の int か確かめる"],
#  "引数":{"item":"チェックポイントの 1 件（dict）"},"戻り値":{"item":"確かめた 1 件"},
#  "副作用":{"対象":"なし"},"エラー":{"ValueError":"形が正しくない"}}
def _check_checkpoint(item):
    # 1 件は dict でなければならない
    if not isinstance(item, dict):
        raise ValueError("checkpoints の各要素は dict である必要があります")
    name = item.get("name")
    # 名前は空でない文字列にする
    if not isinstance(name, str) or not name.strip():
        raise ValueError("name は空でない str である必要があります")
    step = item.get("step")
    # 手順番号は bool を除く int にする
    if isinstance(step, bool) or not isinstance(step, int):
        raise ValueError("step は int である必要があります")
    size = item.get("bytes")
    # 容量は 0 以上の int にする
    if isinstance(size, bool) or not isinstance(size, int) or size < 0:
        raise ValueError("bytes は 0 以上の int である必要があります")
    return item


# {"責務":{"plan_keep":"新しい順に残すチェックポイントを数えながら、件数と容量の両方の上限を守れる所まで残し、残りの名前を返す"},
#  "処理":["上限と一覧の形を確かめる","名前の重複を拒否する","step の大きい順（新しい順）に並べる",
#          "新しい方から、件数と合計容量が上限内なら残す","上限を超えた時点で、それより古いものをすべて削除候補にする",
#          "削除候補を古い順に並べて返す"],
#  "引数":{"checkpoints":"[{\"name\": str, \"step\": int, \"bytes\": int}] の一覧",
#          "max_count":"残す件数の上限（0 以上の int）","max_bytes":"残す合計容量の上限（0 以上の int）"},
#  "戻り値":{"delete":"削除するチェックポイント名の一覧（古い順）"},
#  "副作用":{"対象":"なし（引数の一覧は変更しない）"},"エラー":{"ValueError":"上限が負・int でない、一覧や要素の形が正しくない、名前が重複している"},
#  "補足":["step が同じ時は名前の順で新しさを決める","新しい方から順に残すため、途中で上限を超えたら、それより新しい残りも削除対象にはしない"]}
def plan_keep(checkpoints, max_count, max_bytes):
    # 上限の値を確かめる
    max_count = _check_limit(max_count, "max_count")
    max_bytes = _check_limit(max_bytes, "max_bytes")
    # 一覧は list でなければならない
    if not isinstance(checkpoints, list):
        raise ValueError("checkpoints は list である必要があります")
    items = [_check_checkpoint(item) for item in checkpoints]
    # 名前の重複は保持の判断があいまいになるので拒否する
    names = [item["name"] for item in items]
    if len(set(names)) != len(names):
        raise ValueError("checkpoints の name が重複しています")
    # 新しい順（step の大きい順、同じ時は名前の順）に並べる
    newest_first = sorted(items, key=lambda item: (item["step"], item["name"]), reverse=True)
    kept_count = 0
    kept_bytes = 0
    cut = len(newest_first)
    # 新しい方から、上限内である限り残す
    for index, item in enumerate(newest_first):
        if kept_count + 1 > max_count or kept_bytes + item["bytes"] > max_bytes:
            cut = index
            break
        kept_count += 1
        kept_bytes += item["bytes"]
    # 残りは古い順に削除候補として返す
    delete = [item["name"] for item in reversed(newest_first[cut:])]
    return delete
