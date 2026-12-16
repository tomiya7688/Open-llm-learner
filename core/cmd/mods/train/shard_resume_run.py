# 層の連番シャードの再開の実行（U5103）。writing の目次を shard_resume の判定どおりに扱い、足りないものだけを作り直す。
# 設計上の判断（設計書に値が無いため仮に決める）:
#  - 作り直しの中身は呼び出し側が渡す関数（rebuild_fn）で作る。この関数は、シャードの項目（dict）を受け取り、bytes を返す。
#  - 作り直したシャードの大きさは目次のバイト数と一致しなければ ValueError にする（違う内容を正本の番号に入れないため）。
#  - 作り直しの途中で失敗しても、既に書いたシャードの sha256 は目次に反映しておく（次の再開で残せるように）。
#  - 全シャードの sha256 がそろった時だけ、status を complete にする。
#  - 残すシャードは shard_resume が一致を確かめたものなので、そのまま残す。作り直し前の *.partial は atomic 書き込みが消す。
# 外部接続・GPU は使わない。
# 設計書 docs/design/layer-shards.md の「5. 再開」に対応する。
import hashlib
import os

import shard_atomic_write
import shard_resume
from shard_read import read_manifest_file
from shard_write import write_manifest_file


# {"責務":{"resume_writing":"writing の目次と実ファイルを照合し、足りないシャードだけを rebuild_fn で作り直して目次を更新する"},
#  "処理":["フォルダと関数の指定を検査する","目次を読み、shard_resume.decide_resume で残すものと作り直すものを決める","作り直す各シャードを rebuild_fn で作り、大きさを確かめて atomic に書く","作り直したシャードの sha256 を目次に入れる","全シャードの sha256 がそろえば status を complete にし、目次を置き換える"],
#  "引数":{"dest_dir":"シャードと目次のあるフォルダ（目次の status は writing）","rebuild_fn":"シャードの項目（dict）を受け取り、その中身の bytes を返す関数"},
#  "戻り値":{"result":"kept（残した番号の配列）・rebuilt（作り直した番号の配列）・status（更新後の目次の status）を持つ dict"},
#  "副作用":{"ファイル":"作り直すシャードを書き、manifest.json を置き換える"},
#  "エラー":{"ValueError":"引数が不正、目次が complete、rebuild_fn が bytes を返さない、または大きさが目次と違う時","OSError":"書き込みの失敗はそのまま送出する"}}
def resume_writing(dest_dir, rebuild_fn):
    if not isinstance(dest_dir, str) or dest_dir == "":
        raise ValueError("シャードのフォルダは空でない文字列で指定してください")
    if not callable(rebuild_fn):
        raise ValueError("rebuild_fn は呼び出せる関数にしてください")

    manifest = read_manifest_file(dest_dir)
    # 残すものと作り直すものを、再開の判定に任せる（writing 以外はここで ValueError になる）
    decision = shard_resume.decide_resume(manifest, dest_dir)

    by_number = {shard["number"]: shard for shard in manifest["shards"]}
    rebuilt = []
    for number in decision["rebuild"]:
        entry = by_number[number]
        # 作り直しの中身は呼び出し側に任せ、項目の写しを渡す
        content = rebuild_fn(dict(entry))
        if not isinstance(content, (bytes, bytearray)):
            raise ValueError(f"rebuild_fn は bytes を返してください: {entry['filename']}")
        content = bytes(content)
        # 目次の大きさと違えば、別の内容を正本の番号に入れてしまうので拒否する
        if len(content) != entry["bytes"]:
            raise ValueError(f"作り直したシャードの大きさが目次と違います: {entry['filename']}")
        shard_atomic_write.atomic_write_shard(os.path.join(dest_dir, entry["filename"]), content)
        # 書き終えたものは、途中で失敗しても次の再開で残せるよう目次に記録する
        entry["sha256"] = hashlib.sha256(content).hexdigest()
        rebuilt.append(number)
        # 書いた分を目次に反映してから次へ進む
        write_manifest_file(dest_dir, manifest)

    # 全シャードの sha256 がそろった時だけ complete にする
    if all(shard["sha256"] is not None for shard in manifest["shards"]):
        manifest["status"] = "complete"
    write_manifest_file(dest_dir, manifest)
    return {"kept": decision["keep"], "rebuilt": rebuilt, "status": manifest["status"]}
