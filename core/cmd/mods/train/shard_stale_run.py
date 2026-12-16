# 層の連番シャードの stale 判定の実行（U5105）。正本のファイル群のダイジェストを実際に計算し、目次と照合する。
# 設計上の判断（設計書に値が無いため仮に決める）:
#  - 正本のダイジェストは、各ファイルの sha256（小文字 16 進）を渡された順に連結した文字列の sha256 とする。
#    連結は区切りなしとし、順序が違えば別の値になる（呼び出し側は作成時と同じ順に渡すこと）。
#  - 正本のファイルが無い時は ValueError にする（無いものを基準にして判定しないため）。
#  - 目次の読み込みは shard_read.read_manifest_file を使い、形を確かめてから shard_stale.is_stale で照合する。
# 外部接続・GPU は使わない。ファイルは読み取りのみ。
# 設計書 docs/design/layer-shards.md の「10 節」（stale）に対応する。
import hashlib
import os

import shard_manifest
import shard_stale
from shard_read import read_manifest_file


# {"責務":{"compute_source_digest":"正本のファイル群の sha256 を渡された順に連結し、その sha256 を返す"},
#  "処理":["引数の列とパスを検査する","各ファイルの sha256 を求める","sha256 の文字列を順に連結する","連結した文字列の sha256 を小文字 16 進で返す"],
#  "引数":{"source_paths":"正本のファイルのパスの列（作成時と同じ順）"},
#  "戻り値":{"digest":"小文字 16 進 64 桁のダイジェスト"},
#  "副作用":{"ファイル":"読み取りのみ"},
#  "エラー":{"ValueError":"列が空、要素が空の文字列、またはファイルが無い時"}}
def compute_source_digest(source_paths):
    if not isinstance(source_paths, (list, tuple)) or len(source_paths) == 0:
        raise ValueError("正本のパスは 1 つ以上の列で指定してください")
    parts = []
    for path in source_paths:
        if not isinstance(path, str) or path == "":
            raise ValueError("正本のパスは空でない文字列にしてください")
        if not os.path.isfile(path):
            raise ValueError(f"正本のファイルが見つかりません: {path}")
        # 各ファイルの sha256 を、順に連結する材料にする
        parts.append(shard_manifest.sha256_file(path))
    return hashlib.sha256("".join(parts).encode("ascii")).hexdigest()


# {"責務":{"check_stale":"保存先の目次の source_digest と、現在の正本のダイジェストを照合し、派生が古いかを返す"},
#  "処理":["目次を読んで形を検査する","正本のダイジェストを実際に計算する","shard_stale.is_stale で照合する","stale の真偽と計算したダイジェストを返す"],
#  "引数":{"dest_dir":"シャードと目次のあるフォルダ","source_paths":"正本のファイルのパスの列（作成時と同じ順）"},
#  "戻り値":{"result":"stale（派生が古ければ True）と source_digest（計算した現在のダイジェスト）を持つ dict"},
#  "副作用":{"ファイル":"読み取りのみ"},
#  "エラー":{"ValueError":"フォルダや目次が不正、正本が無い、または目次の source_digest が文字列でない時"}}
def check_stale(dest_dir, source_paths):
    manifest = read_manifest_file(dest_dir)
    digest = compute_source_digest(source_paths)
    return {"stale": shard_stale.is_stale(manifest, digest), "source_digest": digest}
