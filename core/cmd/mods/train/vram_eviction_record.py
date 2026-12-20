# GPU の占有要求に対して退避計画を求め、その結果を状態ファイルへ記録する入口（W04）。
# 判断: 実際のメモリ移動はまだ行わない。計画の記録までが責務。
# 判断: enough が False でも例外にせず記録だけ残し、呼び出し元の実行を止めない。
# 判断: 状態は JSON の list（記録の列）として 1 ファイルに持ち、atomic_io で置き換えて保存する。

import datetime
import json
import os

import atomic_io
import vram_eviction_plan

# {"責務":{"record_eviction_plan":"退避計画を求め、結果（退避候補・解放量・足りたか）を状態ファイルの記録列へ追記する"},
#  "処理":["need_mb と blocks の検証は plan_eviction に任せる","plan_eviction で退避計画を求める","状態ファイルが無ければ空の記録列、あれば読み込む","記録を 1 件作り（時刻・要求者・結果・enough が False の時は退避しきれない旨）末尾に追加する","atomic_io.atomic_write_json で保存する"],
#  "引数":{"state_path":"記録を置く JSON ファイルのパス","blocks":"plan_eviction と同じブロックの list","need_mb":"必要な空き容量（MB）","requester":"要求した利用者名（記録用の文字列）","now":"記録の時刻（省略時は現在の UTC）"},
#  "戻り値":{"record":"追加した記録（dict）。keys: at, requester, need_mb, evict, freed_mb, enough, note"},
#  "副作用":{"ファイル":"state_path を読み、記録を追加して原子的に置き換える。GPU・プロセス・メモリには触れない"},
#  "エラー":{"ValueError":"plan_eviction が不正な入力を拒んだ時、または状態ファイルの形が list でない時"},
#  "補足":"enough が False の時も例外にせず、note に退避しきれない旨を書いて記録する（実行は止めない）"}
def record_eviction_plan(state_path, blocks, need_mb, requester, now=None):
    # 退避計画を求める（不正な入力はここで ValueError になる）
    plan = vram_eviction_plan.plan_eviction(blocks, need_mb)

    # 既存の記録を読む（無ければ空から始める）
    records = _load_records(state_path)

    # 時刻は UTC の秒単位で記録する
    if now is None:
        now = datetime.datetime.now(datetime.timezone.utc)
    at = now.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # 足りない時は、退避しきれない旨を記録に残す（実行は止めない）
    if plan["enough"]:
        note = "退避計画を記録した（実際の退避は未実行）"
    else:
        note = "退避しきれない（必要量に届かない）。実行は止めず、記録のみ残した"

    record = {
        "at": at,
        "requester": requester,
        "need_mb": need_mb,
        "evict": plan["evict"],
        "freed_mb": plan["freed_mb"],
        "enough": plan["enough"],
        "note": note,
    }
    records.append(record)

    # 置き換えで保存し、途中で落ちても壊れた状態を残さない
    atomic_io.atomic_write_json(state_path, records, ensure_ascii=False, indent=2)
    return record


# {"責務":{"_load_records":"状態ファイルの記録列を読む（無ければ空の list）"},
#  "処理":["ファイルが無ければ空の list を返す","あれば JSON を読み、list であることを確かめる"],
#  "引数":{"state_path":"状態ファイルのパス"},
#  "戻り値":{"records":"記録の list"},
#  "副作用":"なし（読むだけ）",
#  "エラー":{"ValueError":"JSON が list でない時"}}
def _load_records(state_path):
    if not os.path.exists(state_path):
        return []
    with open(state_path, "r", encoding="utf-8") as f:
        records = json.load(f)
    if not isinstance(records, list):
        raise ValueError("状態ファイルの形が list ではありません")
    return records
