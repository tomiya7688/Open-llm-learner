# 層の連番シャードの容量上限の実行（U5104）。派生の実ファイルを shard_storage_limit の選び方で消し、目次を更新する。
# 設計上の判断（設計書に値が無いため仮に決める）:
#  - 派生のシャードは、呼び出し側が derived_files（保存先にある派生のファイル名の列）で渡す。
#    ファイル名の先頭 5 桁が番号になり、その番号は目次に無いものでなければならない（衝突は ValueError）。
#  - 目次の shards は正本・目次のシャードとみなし、削除しない（in_manifest=True, derived=False）。
#  - 削除した番号は、目次の shards を外すと連番の検査（00001 から連続）が壊れるため、目次に
#    "evicted"（5 桁の番号の昇順の配列）として記録する。目次の shards の並びは変えない。
#  - 空きの量は free_bytes を省略すると、保存先の disk_usage から求める。
#  - 削除は派生のファイルだけに行い、足りない時は削除せず shortage_bytes で返す。
# 外部接続・GPU は使わない。
# 設計書 docs/design/layer-shards.md の「10 節」（容量）に対応する。
import os
import shutil

import shard_plan
import shard_storage_limit
from shard_read import read_manifest_file
from shard_write import write_manifest_file


# {"責務":{"_derived_number":"派生のファイル名から番号（整数）を取り出し、形を検査する"},
#  "引数":{"name":"派生のファイル名（先頭 5 桁が番号、続けてドット）"},
#  "戻り値":{"number":"番号（整数）"},
#  "エラー":{"ValueError":"文字列でない、先頭が 5 桁の数字でない、または直後がドットでない時"}}
def _derived_number(name):
    if not isinstance(name, str) or name == "":
        raise ValueError("派生のファイル名は空でない文字列にしてください")
    width = shard_plan.NUMBER_WIDTH
    head = name[:width]
    if len(name) <= width or name[width] != "." or not head.isdigit() or len(head) != width:
        raise ValueError(f"派生のファイル名は 5 桁の番号と . で始めてください: {name}")
    return int(head)


# {"責務":{"enforce_storage_limit":"派生の実ファイルを上限と空きの下限に従って古い順に消し、目次に消した番号を記録する"},
#  "処理":["引数を検査し、派生のファイル名と番号を確かめる","目次を読み、正本のシャードの大きさを集める","派生のファイルの大きさを集める（目次の番号と衝突したら拒否）","shard_storage_limit.plan_eviction で削除する番号を選ぶ","選ばれた派生のファイルを消し、目次の evicted を更新して保存する"],
#  "引数":{"dest_dir":"シャードと目次のあるフォルダ","derived_files":"保存先にある派生のファイル名の列","max_derived_bytes":"派生の合計の上限（バイト）","min_free_bytes":"保存先の空きの下限（バイト）","free_bytes":"現在の空き（バイト）。省略時は保存先から求める"},
#  "戻り値":{"result":"deleted（消したファイル名の配列）・freed_bytes（解放したバイト数）・shortage_bytes（足りないバイト数）を持つ dict"},
#  "副作用":{"ファイル":"選ばれた派生のファイルを消し、manifest.json を置き換える（何も消さなければ目次は変えない）"},
#  "エラー":{"ValueError":"引数が不正、派生の名前が不正、番号が目次と衝突、派生のファイルが無い時","OSError":"削除や書き込みの失敗はそのまま送出する"}}
def enforce_storage_limit(dest_dir, derived_files, max_derived_bytes, min_free_bytes, free_bytes=None):
    if not isinstance(dest_dir, str) or dest_dir == "":
        raise ValueError("保存先のフォルダは空でない文字列にしてください")
    if not isinstance(derived_files, (list, tuple)):
        raise ValueError("derived_files は list または tuple にしてください")

    manifest = read_manifest_file(dest_dir)
    shards = []
    manifest_numbers = set()
    for shard in manifest["shards"]:
        number = int(shard["number"])
        manifest_numbers.add(number)
        path = os.path.join(dest_dir, shard["filename"])
        if not os.path.isfile(path):
            raise ValueError(f"正本のシャードが見つかりません: {shard['filename']}")
        # 正本と目次のシャードは、削除の候補にしない（derived=False, in_manifest=True）
        shards.append({"number": number, "bytes": os.path.getsize(path), "derived": False, "in_manifest": True})

    # 派生のファイルは、番号が目次と衝突していれば拒否する
    derived_paths = {}
    for name in derived_files:
        number = _derived_number(name)
        if number in manifest_numbers or number in derived_paths:
            raise ValueError(f"派生の番号が目次や他の派生と衝突しています: {name}")
        path = os.path.join(dest_dir, name)
        if not os.path.isfile(path):
            raise ValueError(f"派生のファイルが見つかりません: {name}")
        derived_paths[number] = name
        shards.append({"number": number, "bytes": os.path.getsize(path), "derived": True, "in_manifest": False})

    # 空きは呼び出し側の指定が無ければ保存先から求める
    if free_bytes is None:
        free_bytes = shutil.disk_usage(dest_dir).free

    plan = shard_storage_limit.plan_eviction(shards, max_derived_bytes, min_free_bytes, free_bytes)

    deleted = []
    for number in plan["delete"]:
        name = derived_paths[number]
        os.remove(os.path.join(dest_dir, name))
        deleted.append(name)

    # 消した番号だけ目次に記録する（目次の shards の並びは変えない）
    if deleted:
        evicted = sorted(set(manifest.get("evicted", [])) | {str(n).zfill(shard_plan.NUMBER_WIDTH) for n in plan["delete"]})
        manifest["evicted"] = evicted
        write_manifest_file(dest_dir, manifest)

    return {"deleted": deleted, "freed_bytes": plan["freed_bytes"], "shortage_bytes": plan["shortage_bytes"]}
