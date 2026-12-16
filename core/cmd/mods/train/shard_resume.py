# 層の連番シャードの再開判定（U4904）。status が writing の目次を、実ファイルの sha256 と照合し、残すものと作り直すものを分ける。
# 外部接続・GPU は使わない。ファイルは読み取りだけで、消すのは呼び出し側の役目とする（判定は純粋に返すだけにする）。
# 設計書 docs/design/layer-shards.md の「5. 再開」に対応する。
# {"責務":{"module":"writing の目次と実ファイルを照合し、残すシャードと作り直すシャードを分けて返す"},
#  "処理":["目次の形を検査し、status が writing か確かめる","シャードごとにファイルの有無と sha256 を照合する","照合できたものは残し、無い・未記録・不一致のものは作り直す"],
#  "補足":["設計書に無い値は次のとおり仮に決める",
#         "status が complete の目次は再開の対象ではないので ValueError にする（作り直す必要が無いため）",
#         "一時ファイル（*.partial）は目次に載らないので、残すものにも作り直すものにも入れない。呼び出し側が掃除する",
#         "reasons は作り直す理由を示す。missing は無い、unrecorded は目次に sha256 が無い、mismatch は sha256 が一致しない"]}
import os

import shard_manifest


# {"責務":{"_classify_shard":"1 つのシャードについて、残すか作り直すかと理由を決める"},
#  "処理":["ファイルが無ければ missing とする","目次に sha256 が無ければ unrecorded とする","実ファイルの sha256 が目次と違えば mismatch とする","どれにも当たらなければ残す"],
#  "引数":{"shard":"目次のシャードの項目","shard_dir":"シャードのあるフォルダ"},
#  "戻り値":{"reason":"作り直す理由（missing・unrecorded・mismatch）。残す時は None"},
#  "副作用":{"ファイル":"読み取りのみ"}}
def _classify_shard(shard, shard_dir):
    path = os.path.join(shard_dir, shard["filename"])
    # 実ファイルが無い（書き込み前に止まった）時は作り直す
    if not os.path.isfile(path):
        return "missing"
    # 目次に記録が無いものは、中身を確かめられないので作り直す
    if shard["sha256"] is None:
        return "unrecorded"
    # 記録と実ファイルが違えば、途中で壊れたものとみなして作り直す
    if shard_manifest.sha256_file(path) != shard["sha256"]:
        return "mismatch"
    return None


# {"責務":{"decide_resume":"writing の目次と実ファイルを照合し、残すシャードと作り直すシャードを分けて返す"},
#  "処理":["目次の形を verify_manifest で検査する","status が writing か確かめる","各シャードを照合して、残すか作り直すかを決める","残す番号と作り直す番号を、通り道の順に分けて返す"],
#  "引数":{"manifest":"目次の dict（status は writing）","shard_dir":"シャードのあるフォルダ"},
#  "戻り値":{"keep":"残してよいシャードの番号（5 桁の文字列）の配列","rebuild":"作り直すシャードの番号の配列","reasons":"作り直す番号から理由（missing・unrecorded・mismatch）への dict"},
#  "副作用":{"ファイル":"読み取りのみ。作り直すファイルは消さない"},
#  "エラー":{"ValueError":"目次の形が不正、status が writing でない、またはフォルダの指定が不正な時"}}
def decide_resume(manifest, shard_dir):
    if not isinstance(shard_dir, str) or shard_dir == "":
        raise ValueError("シャードのフォルダは空でない文字列で指定してください")
    # 目次の形（番号の順や sha256 の形）が正しいことを先に確かめる
    shard_manifest.verify_manifest(manifest)
    if manifest["status"] != "writing":
        raise ValueError("再開の判定は status が writing の目次だけが対象です")

    keep = []
    rebuild = []
    reasons = {}
    for shard in manifest["shards"]:
        reason = _classify_shard(shard, shard_dir)
        if reason is None:
            keep.append(shard["number"])
        else:
            rebuild.append(shard["number"])
            reasons[shard["number"]] = reason
    return {"keep": keep, "rebuild": rebuild, "reasons": reasons}
