# 層の連番シャードの目次（manifest）の作成と検査（U4902）。計画（U4901）から目次の dict を作り、各シャードの順番と sha256 を検査する。
# 外部接続・GPU は使わない。ファイルを読むのは verify_manifest に保存先を渡した時だけ（sha256 の照合）。
# 設計書 docs/design/layer-shards.md の「3. 目次（manifest.json）」に対応する。
# {"責務":{"module":"シャードの目次を作り、順番・構造・sha256 を検査する"},
#  "処理":["build_manifest で計画と sha256 から目次を作る","verify_manifest で目次の形、番号の順、sha256 の形を検査する","保存先を渡された時は実ファイルの sha256 と照合する"],
#  "補足":["設計書に無い値は次のとおり仮に決める",
#         "version は 1 とする（形式の最初の版）",
#         "dtype と shape は層ごとの情報（layer_meta）があれば入れ、無ければ null にする",
#         "sha256 は小文字 16 進 64 桁の文字列。status が writing の時だけ、まだ書いていないシャードを null にできる",
#         "status が complete の時は、全シャードの sha256 が必要"]}
import hashlib
import os
import re

# 目次の形式名（設計書の固定値）
FORMAT = "open-llm-learner.layer-shards"
# 形式の版（仮の決定値）
VERSION = 1
# 目次の状態（設計書の値）
STATUSES = ("writing", "complete")
# sha256 の形（小文字 16 進 64 桁）
_SHA256_PATTERN = re.compile(r"^[0-9a-f]{64}$")
# 読み込み時の一度に読むバイト数（大きなシャードでもメモリを使い切らないため）
_READ_CHUNK = 1024 * 1024


# {"責務":{"sha256_file":"ファイルの内容の sha256 を小文字 16 進で求める"},
#  "処理":["ファイルを一定の大きさずつ読む","sha256 を順に更新する","16 進の文字列にする"],
#  "引数":{"path":"ハッシュを求めるファイルのパス"},
#  "戻り値":{"digest":"小文字 16 進 64 桁の sha256"},
#  "副作用":{"ファイル":"読み取りのみ"},
#  "エラー":{"OSError":"ファイルが無い、または読めない時は例外をそのまま送出する"}}
def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        # 一定の大きさずつ読み、大きなファイルでもメモリを使い切らないようにする
        while True:
            chunk = f.read(_READ_CHUNK)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


# {"責務":{"_check_sha256":"sha256 の値が小文字 16 進 64 桁の文字列であることを確かめる"},
#  "引数":{"value":"検査する値","where":"エラーメッセージに入れる場所の説明"},
#  "戻り値":{"型":"なし"},
#  "エラー":{"ValueError":"文字列でない、または形が違う時"}}
def _check_sha256(value, where):
    if not isinstance(value, str) or not _SHA256_PATTERN.match(value):
        raise ValueError(f"sha256 の形が不正です（小文字 16 進 64 桁）: {where}")


# {"責務":{"build_manifest":"計画と sha256 から、シャードの目次の dict を作る"},
#  "処理":["計画が空でないか、各要素に必要な項目があるか検査する","sha256 の対応を確かめる（writing では未記録を許し、complete では全件必須）","目次の dict を、設計書の項目どおりに組み立てる"],
#  "引数":{"plan":"U4901 の plan_shards が返したシャードの配列","source_digest":"正本の重みのダイジェスト（空でない文字列）","architecture":"構造の名前と主要な寸法（dict）","sha256s":"ファイル名から sha256 への dict。未書き込みのシャードは None でもよい（writing の時だけ）","status":"writing または complete","layer_meta":"層の名前から {dtype, shape} への dict。無い層は null にする（省略可）","version":"形式の版（省略時は VERSION）"},
#  "戻り値":{"manifest":"目次の dict（format, version, source_digest, architecture, shards, status）"},
#  "エラー":{"ValueError":"計画や引数が不正、sha256 が不正、または complete で sha256 が足りない時"}}
def build_manifest(plan, source_digest, architecture, sha256s, status="writing", layer_meta=None, version=VERSION):
    if not isinstance(plan, (list, tuple)) or len(plan) == 0:
        raise ValueError("計画は 1 件以上のシャードの配列にしてください")
    if not isinstance(source_digest, str) or source_digest == "":
        raise ValueError("source_digest は空でない文字列にしてください")
    if not isinstance(architecture, dict):
        raise ValueError("architecture は dict にしてください")
    if status not in STATUSES:
        raise ValueError(f"status は writing か complete にしてください: {status}")
    if not isinstance(sha256s, dict):
        raise ValueError("sha256s は ファイル名から sha256 への dict にしてください")
    if layer_meta is not None and not isinstance(layer_meta, dict):
        raise ValueError("layer_meta は dict にしてください")
    meta = layer_meta or {}

    shards = []
    for item in plan:
        # 計画の 1 件に必要な項目が揃っているか確かめる
        for key in ("number", "filename", "layer", "part", "parts", "bytes"):
            if key not in item:
                raise ValueError(f"計画の項目が足りません: {key}")
        filename = item["filename"]
        value = sha256s.get(filename)
        if value is None:
            # 未書き込みは writing の時だけ許す
            if status == "complete":
                raise ValueError(f"complete の目次には全シャードの sha256 が必要です: {filename}")
        else:
            _check_sha256(value, filename)
        info = meta.get(item["layer"]) or {}
        shards.append({
            "number": item["number"],
            "filename": filename,
            "layer": item["layer"],
            "part": item["part"],
            "parts": item["parts"],
            "dtype": info.get("dtype"),
            "shape": info.get("shape"),
            "bytes": item["bytes"],
            "sha256": value,
        })

    return {
        "format": FORMAT,
        "version": version,
        "source_digest": source_digest,
        "architecture": architecture,
        "shards": shards,
        "status": status,
    }


# {"責務":{"verify_manifest":"目次の形と番号の順、sha256 の形を検査し、保存先があれば実ファイルの sha256 と照合する"},
#  "処理":["形式名・版・状態・ダイジェスト・構造を検査する","シャードの番号が 00001 から順に連続しているか確かめる","ファイル名が番号と拡張子で作られ、重複が無いか確かめる","sha256 の形を確かめる","shard_dir があれば各ファイルの有無と sha256 を照合する"],
#  "引数":{"manifest":"目次の dict","shard_dir":"シャードのあるフォルダ（省略時はファイルを読まない）"},
#  "戻り値":{"count":"検査したシャードの数"},
#  "副作用":{"ファイル":"shard_dir を指定した時だけ、各シャードを読み取る"},
#  "エラー":{"ValueError":"目次の形が不正、番号の順が違う、sha256 が不正、ファイルが無い、または sha256 が一致しない時"}}
def verify_manifest(manifest, shard_dir=None):
    if not isinstance(manifest, dict):
        raise ValueError("目次は dict にしてください")
    if manifest.get("format") != FORMAT:
        raise ValueError(f"目次の format が違います: {manifest.get('format')}")
    version = manifest.get("version")
    if isinstance(version, bool) or not isinstance(version, int) or version < 1:
        raise ValueError("目次の version は 1 以上の整数にしてください")
    if manifest.get("status") not in STATUSES:
        raise ValueError(f"目次の status が不正です: {manifest.get('status')}")
    source_digest = manifest.get("source_digest")
    if not isinstance(source_digest, str) or source_digest == "":
        raise ValueError("目次の source_digest は空でない文字列にしてください")
    if not isinstance(manifest.get("architecture"), dict):
        raise ValueError("目次の architecture は dict にしてください")

    shards = manifest.get("shards")
    if not isinstance(shards, list) or len(shards) == 0:
        raise ValueError("目次の shards は 1 件以上の配列にしてください")

    seen_files = set()
    for index, shard in enumerate(shards, start=1):
        if not isinstance(shard, dict):
            raise ValueError(f"シャードの項目が dict ではありません: {index}")
        # 番号は通り道の順に 00001 から連続していなければならない
        expected = str(index).zfill(5)
        if shard.get("number") != expected:
            raise ValueError(f"シャードの番号が順番どおりではありません: 期待 {expected}、実際 {shard.get('number')}")
        filename = shard.get("filename")
        if not isinstance(filename, str) or not filename.startswith(expected + ".") or filename == expected + ".":
            raise ValueError(f"ファイル名が番号と合っていません: {filename}")
        if filename in seen_files:
            raise ValueError(f"ファイル名が重複しています: {filename}")
        seen_files.add(filename)

        nbytes = shard.get("bytes")
        if isinstance(nbytes, bool) or not isinstance(nbytes, int) or nbytes < 0:
            raise ValueError(f"バイト数は 0 以上の整数にしてください: {filename}")

        digest = shard.get("sha256")
        if digest is None:
            # 未書き込みの sha256 は writing の時だけ許す
            if manifest["status"] == "complete":
                raise ValueError(f"complete の目次には sha256 が必要です: {filename}")
        else:
            _check_sha256(digest, filename)

    # 保存先が無ければ、形の検査だけで終わる
    if shard_dir is None:
        return {"count": len(shards)}

    for shard in shards:
        path = os.path.join(shard_dir, shard["filename"])
        if not os.path.isfile(path):
            raise ValueError(f"シャードのファイルが見つかりません: {shard['filename']}")
        if shard["sha256"] is None:
            raise ValueError(f"sha256 が無いため照合できません: {shard['filename']}")
        actual = sha256_file(path)
        if actual != shard["sha256"]:
            raise ValueError(f"sha256 が一致しません: {shard['filename']}")
    return {"count": len(shards)}
