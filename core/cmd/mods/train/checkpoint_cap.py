# チェックポイントの件数・容量の上限で、消すものの名前を決める純粋な関数（checkpoint_cap）。ファイルの削除や通信はしない。


# {"責務":{"_check_cap":"上限の値が int（bool 以外）であることを確かめる"},
#  "処理":["値が bool でないか確かめる","値が int か確かめる"],
#  "引数":{"value":"確かめる上限の値","label":"エラー文に出す項目名"},"戻り値":{"value":"確かめた上限の値"},
#  "副作用":{"対象":"なし"},"エラー":{"ValueError":"int でない、または bool"}}
def _check_cap(value, label):
    # bool は int の一種だが、上限としては受け付けない
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{label} は int である必要があります")
    return value


# {"責務":{"_check_entry":"一覧の 1 件が name・mtime・bytes を持つ正しい形か確かめる"},
#  "処理":["dict か確かめる","name が空でない str か確かめる","mtime が数値（bool 以外）か確かめる","bytes が 0 以上の int か確かめる"],
#  "引数":{"item":"一覧の 1 件（dict）"},"戻り値":{"item":"確かめた 1 件"},
#  "副作用":{"対象":"なし"},"エラー":{"ValueError":"形が正しくない"}}
def _check_entry(item):
    # 1 件は dict でなければならない
    if not isinstance(item, dict):
        raise ValueError("entries の各要素は dict である必要があります")
    name = item.get("name")
    # 名前は空でない文字列にする
    if not isinstance(name, str) or not name.strip():
        raise ValueError("name は空でない str である必要があります")
    mtime = item.get("mtime")
    # 更新時刻は bool を除く数値にする
    if isinstance(mtime, bool) or not isinstance(mtime, (int, float)):
        raise ValueError("mtime は数値である必要があります")
    size = item.get("bytes")
    # 容量は 0 以上の int にする
    if isinstance(size, bool) or not isinstance(size, int) or size < 0:
        raise ValueError("bytes は 0 以上の int である必要があります")
    return item


# {"責務":{"plan_cap":"件数と合計容量の上限を守るために消すものの名前を、古い順に返す"},
#  "処理":["上限の値と一覧の形を確かめる","名前の重複を拒否する","更新時刻の新しい順（同時刻は名前の大きい順）に並べる",
#          "新しい方から、件数と合計容量が上限内に収まる間は残す","収まらなくなった時点で、それより古いものをすべて削除候補にする",
#          "上限が 0 以下の項目は無効として判定しない"],
#  "引数":{"entries":"[{\"name\": str, \"mtime\": 数値, \"bytes\": int}] の一覧",
#          "max_count":"残す件数の上限（0 以下で無効）","max_bytes":"残す合計容量の上限（0 以下で無効）"},
#  "戻り値":{"delete":"削除する名前の一覧（古い順）"},
#  "副作用":{"対象":"なし（引数の一覧は変更しない）"},
#  "エラー":{"ValueError":"上限が int でない、一覧や要素の形が正しくない、名前が重複している"},
#  "補足":["同時刻のものは名前の順で、名前が小さいほうを古いとみなす","両方の上限が 0 以下なら空の一覧を返す"]}
def plan_cap(entries, max_count, max_bytes):
    # 上限の値を確かめる
    max_count = _check_cap(max_count, "max_count")
    max_bytes = _check_cap(max_bytes, "max_bytes")
    # 一覧は list でなければならない
    if not isinstance(entries, list):
        raise ValueError("entries は list である必要があります")
    items = [_check_entry(item) for item in entries]
    # 名前の重複は残す判断があいまいになるので拒否する
    names = [item["name"] for item in items]
    if len(set(names)) != len(names):
        raise ValueError("name が重複しています")
    # 新しい順に並べる（同時刻は名前の大きいほうを新しいとみなす）
    newest_first = sorted(items, key=lambda it: (it["mtime"], it["name"]), reverse=True)
    keep_count = 0
    keep_bytes = 0
    delete = []
    # 新しい方から残す。一度超えたら、それより古いものは全部消す
    over = False
    for item in newest_first:
        if not over:
            next_count = keep_count + 1
            next_bytes = keep_bytes + item["bytes"]
            count_ok = max_count <= 0 or next_count <= max_count
            bytes_ok = max_bytes <= 0 or next_bytes <= max_bytes
            if count_ok and bytes_ok:
                keep_count = next_count
                keep_bytes = next_bytes
                continue
            over = True
        delete.append(item)
    # 消す対象は古い順に返す
    delete.reverse()
    return [item["name"] for item in delete]
