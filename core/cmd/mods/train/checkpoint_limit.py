# チェックポイントの件数と容量の上限（U2906）。保存の一覧から、最良の印のものを必ず残し、残りを新しい順に件数と合計容量の上限の内で残す。ファイルには触れない。
# {"責務":{"module":"保存の一覧と上限の検査、最良の印の保持、新しい順の選択、残す名前と削る名前の列の返却"},
#  "処理":["_validate_items で一覧と各項目を検査する","_validate_limits で上限を検査する","select_checkpoints で残す名前と削る名前を決める"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}

import math


# {"責務":{"_is_real":"値が数（真偽値を除く int・float）かどうかを判定する"},
#  "処理":["真偽値は数として扱わない","int か float かを返す"],
#  "引数":{"value":"判定する値"},"戻り値":"数なら True、それ以外は False",
#  "エラー":"なし（判定のみ）"}
def _is_real(value):
    # bool は int の下位型なので、先に除外する
    if isinstance(value, bool):
        return False
    return isinstance(value, (int, float))


# {"責務":{"_validate_items":"保存の一覧と、各項目の名前・順番・容量・最良の印を検査する"},
#  "処理":["一覧が列か組かを確かめる","各項目が辞書で、名前が空でない文字列で重複しないことを確かめる","order は整数、bytes は 0 以上の有限の数、best は真偽値であることを確かめる"],
#  "引数":{"items":"保存の一覧"},"戻り値":"なし（不正なら例外）",
#  "エラー":"不正な項目は ValueError"}
def _validate_items(items):
    if not isinstance(items, (list, tuple)):
        raise ValueError("保存の一覧は列にしてください")
    seen = set()
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("保存の項目は辞書にしてください")
        name = item.get("name")
        if not isinstance(name, str) or name.strip() == "":
            raise ValueError("名前は空でない文字列にしてください")
        if name in seen:
            raise ValueError(f"名前が重複しています: {name}")
        seen.add(name)
        order = item.get("order")
        # 真偽値は整数として扱わない
        if isinstance(order, bool) or not isinstance(order, int):
            raise ValueError(f"順番は整数にしてください: {name}")
        size = item.get("bytes")
        if not _is_real(size):
            raise ValueError(f"容量は数にしてください: {name}")
        # 整数の大きさは有限として扱い、小数は NaN と無限大を拒否する
        if isinstance(size, float) and not math.isfinite(size):
            raise ValueError(f"容量は有限の数にしてください: {name}")
        if size < 0:
            raise ValueError(f"容量は 0 以上にしてください: {name}")
        if not isinstance(item.get("best"), bool):
            raise ValueError(f"最良の印は真偽値にしてください: {name}")


# {"責務":{"_validate_limits":"件数の上限と容量の上限を検査する"},
#  "処理":["件数の上限は整数で 1 以上であることを確かめる","容量の上限は有限の数で 0 以上であることを確かめる"],
#  "引数":{"max_count":"件数の上限","max_bytes":"容量の上限（バイト）"},"戻り値":"なし（不正なら例外）",
#  "エラー":"不正な上限は ValueError"}
def _validate_limits(max_count, max_bytes):
    # 真偽値は整数として扱わない
    if isinstance(max_count, bool) or not isinstance(max_count, int):
        raise ValueError("件数の上限は整数にしてください")
    if max_count < 1:
        raise ValueError("件数の上限は 1 以上にしてください")
    if not _is_real(max_bytes):
        raise ValueError("容量の上限は数にしてください")
    if isinstance(max_bytes, float) and not math.isfinite(max_bytes):
        raise ValueError("容量の上限は有限の数にしてください")
    if max_bytes < 0:
        raise ValueError("容量の上限は 0 以上にしてください")


# {"責務":{"select_checkpoints":"保存の一覧から、残す名前と削る名前を決める。最良の印のものは必ず残し、残りを新しい順に件数と合計容量の上限の内で残す"},
#  "処理":["一覧と上限を検査する","最良の印のものを先に残し、件数と容量を数える","残りを新しい順（order の大きい順、同順位は入力の順）に見て、上限に収まるものを残す（収まらないものは飛ばして次を見る）","残す名前と削る名前を、入力の order 順に並べて返す"],
#  "引数":{"items":"保存の一覧（name・order・bytes・best の辞書の列）","max_count":"残す件数の上限（1 以上）","max_bytes":"残す合計容量の上限（バイト、0 以上）"},
#  "戻り値":{"keep":"残す名前の列","drop":"削る名前の列"},
#  "エラー":"上限が負・件数が 1 未満・容量が NaN や無限大・名前が重複・真偽値を数として渡した場合は ValueError",
#  "補足":"最良の印のものは上限を超えても残す。その分は件数と容量の計算に含めてから、残りを選ぶ"}
def select_checkpoints(items, max_count, max_bytes):
    _validate_items(items)
    _validate_limits(max_count, max_bytes)

    # 入力の順を保つ安定したソート（同じ order は入力の順）
    ordered = sorted(items, key=lambda it: it["order"])

    keep = set()
    count = 0
    total = 0
    # 最良の印のものは上限に関係なく残し、件数と容量を先に数える
    for item in ordered:
        if item["best"]:
            keep.add(item["name"])
            count += 1
            total += item["bytes"]

    # 残りを新しい順に見る（order が大きいほど新しい。同順位は入力の順を保つ）
    newest_first = sorted(
        (it for it in ordered if not it["best"]),
        key=lambda it: -it["order"],
    )
    for item in newest_first:
        # 上限に収まらないものは飛ばし、より新しい中で収まるものを残す
        if count + 1 > max_count or total + item["bytes"] > max_bytes:
            continue
        keep.add(item["name"])
        count += 1
        total += item["bytes"]

    result_keep = [it["name"] for it in ordered if it["name"] in keep]
    result_drop = [it["name"] for it in ordered if it["name"] not in keep]
    return {"keep": result_keep, "drop": result_drop}
