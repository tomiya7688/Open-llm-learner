# 層の連番シャードの容量上限と削除順（U4906）。
# 設計上の判断（設計書に値が無いため仮に決める）:
#  - 派生シャードの合計が上限（max_derived_bytes）を超える量と、保存先の空きが下限（min_free_bytes）を
#    下回る量のうち大きい方を「必要な解放量」とする。派生シャードを消すと両方が同じ量だけ改善するため。
#  - 削除候補は「派生」かつ「目次に載っていない」シャードだけとする（ユーザー指示どおり、目次に載るものは選ばない）。
#  - 候補は番号の小さい順（最も前の層の派生から）に選ぶ。
#  - 必要量を満たした時点で選ぶのをやめる。足りない時は、選んだ分と不足量を返す（削除は行わない）。
#  - シャードの形は dict（number・bytes・derived・in_manifest）とし、番号は一意であること。


# {"責務":{"_check_int":"値が 0 以上の整数（bool を除く）かを検査する"},
#  "引数":{"value":"検査する値","name":"エラー文に出す項目名"},
#  "戻り値":{"型":"なし"},"エラー":{"ValueError":"整数でない、または負の値の場合"}}
def _check_int(value, name):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{name} は 0 以上の整数である必要があります")


# {"責務":{"_check_shard":"シャードの記述（dict）の形と値を検査する"},
#  "引数":{"shard":"検査するシャードの記述"},
#  "戻り値":{"型":"なし"},"エラー":{"ValueError":"dict でない、項目が欠けている、型が違う場合"}}
def _check_shard(shard):
    if not isinstance(shard, dict):
        raise ValueError("シャードの記述は dict である必要があります")
    for key in ("number", "bytes", "derived", "in_manifest"):
        if key not in shard:
            raise ValueError(f"シャードの記述に {key} がありません")
    _check_int(shard["number"], "number")
    _check_int(shard["bytes"], "bytes")
    if not isinstance(shard["derived"], bool) or not isinstance(shard["in_manifest"], bool):
        raise ValueError("derived と in_manifest は bool である必要があります")


# {"責務":{"plan_eviction":"上限と空きの下限を満たすために、削除してよい派生シャードを古い順に選ぶ"},
#  "処理":["各シャードの記述と値を検査し、番号の重複を拒否する","派生の合計と空きから必要な解放量を求める","派生かつ目次に載っていないシャードを番号の小さい順に並べる","必要量に達するまで順に選ぶ","選んだ番号・解放量・不足量を返す（削除はしない）"],
#  "引数":{"shards":"シャードの記述（dict）の列。number・bytes・derived・in_manifest を持つ","max_derived_bytes":"派生シャードの合計の上限（バイト）","min_free_bytes":"保存先の空きの下限（バイト）","free_bytes":"現在の保存先の空き（バイト）"},
#  "戻り値":{"型":"dict","delete":"削除してよいシャードの番号（古い順）の list","freed_bytes":"選んだシャードの合計バイト数","shortage_bytes":"必要量に対して足りないバイト数（足りれば 0）"},
#  "副作用":{"ファイル":"なし","外部接続":"なし"},
#  "エラー":{"ValueError":"引数の型や値が不正、シャードの記述が不正、番号が重複する場合"}}
def plan_eviction(shards, max_derived_bytes, min_free_bytes, free_bytes):
    if not isinstance(shards, (list, tuple)):
        raise ValueError("shards は list または tuple である必要があります")
    _check_int(max_derived_bytes, "max_derived_bytes")
    _check_int(min_free_bytes, "min_free_bytes")
    _check_int(free_bytes, "free_bytes")

    seen = set()
    for shard in shards:
        _check_shard(shard)
        if shard["number"] in seen:
            raise ValueError(f"シャードの番号が重複しています: {shard['number']}")
        seen.add(shard["number"])

    # 派生シャードの合計が上限を超える量
    derived_total = sum(s["bytes"] for s in shards if s["derived"])
    over_limit = max(0, derived_total - max_derived_bytes)
    # 保存先の空きが下限を下回る量
    free_shortage = max(0, min_free_bytes - free_bytes)
    required = max(over_limit, free_shortage)

    # 削除候補は派生で、目次に載っていないものだけ。正本と目次のシャードは選ばない。
    candidates = sorted(
        (s for s in shards if s["derived"] and not s["in_manifest"]),
        key=lambda s: s["number"],
    )

    delete = []
    freed = 0
    for shard in candidates:
        if freed >= required:
            break
        delete.append(shard["number"])
        freed += shard["bytes"]

    shortage = max(0, required - freed)
    return {"delete": delete, "freed_bytes": freed, "shortage_bytes": shortage}
