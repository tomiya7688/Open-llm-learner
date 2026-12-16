# 層の連番シャードの読み込み（U5102）。目次の順に 1 シャードずつ読み、sha256 を検査して 1 件ずつ返す。
# 設計上の判断（設計書に値が無いため仮に決める）:
#  - 目次の読み込みは、JSON を解いて shard_manifest.verify_manifest で形を検査するところまでにする。
#    保存先を渡さないので、ここでは全シャードを先に読まない（1 件ずつ読む設計を守るため）。
#  - 読み込みは status が complete の目次だけを対象にする（writing は再開の対象で、U5103 が扱う）。
#  - 読み込み・検査の失敗は、呼び出し時（読み込みの開始時）か、該当シャードを読んだ時に ValueError にする。
#  - 返す 1 件は、目次の項目（number・filename・layer・part・parts・bytes）と、中身のバイト列 data。
#    解放は呼び出し側に任せる（このモジュールは参照を保持しない）。
# 外部接続・GPU は使わない。
# 設計書 docs/design/layer-shards.md の「5. 再開」「10 節」に対応する。
import hashlib
import json
import os

import shard_manifest
from shard_write import MANIFEST_NAME


# {"責務":{"read_manifest_file":"dest_dir の目次（manifest.json）を読み、形を検査して dict にする"},
#  "処理":["目次のファイルが有るか確かめる","UTF-8 の JSON として読む","shard_manifest.verify_manifest で形を検査する"],
#  "引数":{"dest_dir":"目次のあるフォルダ"},
#  "戻り値":{"manifest":"検査済みの目次の dict"},
#  "副作用":{"ファイル":"読み取りのみ"},
#  "エラー":{"ValueError":"フォルダの指定が不正、目次が無い、JSON が壊れている、または目次の形が不正な時"}}
def read_manifest_file(dest_dir):
    if not isinstance(dest_dir, str) or dest_dir == "":
        raise ValueError("シャードのフォルダは空でない文字列で指定してください")
    path = os.path.join(dest_dir, MANIFEST_NAME)
    if not os.path.isfile(path):
        raise ValueError(f"目次が見つかりません: {MANIFEST_NAME}")
    with open(path, "rb") as f:
        raw = f.read()
    try:
        manifest = json.loads(raw.decode("utf-8"))
    except ValueError as e:
        # JSON の誤りも UTF-8 の誤りも、ValueError として呼び出し側に返す
        raise ValueError("目次の JSON が壊れています") from e
    # 形（番号の順、sha256 の形）を先に確かめる
    shard_manifest.verify_manifest(manifest)
    return manifest


# {"責務":{"_iter_shards":"目次のシャードを順に 1 件ずつ読み、sha256 とバイト数を検査して返すジェネレータ"},
#  "処理":["目次の順に 1 件ずつ取り出す","ファイルを 1 回だけ読み、バイト数と sha256 を照合する","項目とバイト列を 1 件の dict にして yield する"],
#  "引数":{"dest_dir":"シャードのあるフォルダ","shards":"目次の shards の配列"},
#  "戻り値":{"item":"各シャードの dict（number・filename・layer・part・parts・bytes・data）を 1 件ずつ yield する"},
#  "副作用":{"ファイル":"読み取りのみ"},
#  "エラー":{"ValueError":"ファイルが無い、バイト数が違う、または sha256 が一致しない時"}}
def _iter_shards(dest_dir, shards):
    for shard in shards:
        path = os.path.join(dest_dir, shard["filename"])
        if not os.path.isfile(path):
            raise ValueError(f"シャードのファイルが見つかりません: {shard['filename']}")
        with open(path, "rb") as f:
            data = f.read()
        # 目次のバイト数と違えば、途中で切れたものとして拒否する
        if len(data) != shard["bytes"]:
            raise ValueError(f"シャードのバイト数が目次と違います: {shard['filename']}")
        # 内容の sha256 が目次と一致しなければ、壊れたものとして拒否する
        if hashlib.sha256(data).hexdigest() != shard["sha256"]:
            raise ValueError(f"sha256 が一致しません: {shard['filename']}")
        yield {
            "number": shard["number"],
            "filename": shard["filename"],
            "layer": shard["layer"],
            "part": shard["part"],
            "parts": shard["parts"],
            "bytes": shard["bytes"],
            "data": data,
        }


# {"責務":{"read_shards":"complete の目次の順に、シャードを 1 件ずつ読んで検査済みの項目として返す"},
#  "処理":["フォルダの指定を検査する","目次を読んで形を検査する","status が complete か確かめる","シャードを 1 件ずつ読むジェネレータを返す"],
#  "引数":{"dest_dir":"シャードと目次のあるフォルダ"},
#  "戻り値":{"generator":"各シャードの dict（number・filename・layer・part・parts・bytes・data）を目次の順に 1 件ずつ返すジェネレータ。読み終えた後の解放は呼び出し側が行う"},
#  "副作用":{"ファイル":"読み取りのみ"},
#  "エラー":{"ValueError":"フォルダや目次が不正、status が complete でない時（呼び出し時に送出）。シャードの sha256 が一致しない時は、そのシャードを読んだ時に送出する"}}
def read_shards(dest_dir):
    manifest = read_manifest_file(dest_dir)
    if manifest["status"] != "complete":
        raise ValueError("読み込みは status が complete の目次だけが対象です")
    # 検査は呼び出し時に済ませ、中身の読み込みだけをジェネレータに任せる
    return _iter_shards(dest_dir, manifest["shards"])
