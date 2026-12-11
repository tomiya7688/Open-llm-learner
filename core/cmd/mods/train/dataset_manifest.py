# 処理済み dataset の manifest の記録と再現の検査（U523）。
# {"責務":{"module":"入力ファイル群の digest・source 参照・mapping・split の seed を一つの JSON に記録し、同じ入力から再現できるかを検査する"},
#  "処理":["各ファイルの sha256 を求める","内容の digest を整列して全体 digest を作る（入力順に依らない）","manifest を原子的に保存する","入力が manifest と一致するか検査する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"write_manifest だけが書く。外部の通信はしない"}}
import hashlib
import json
import os

from atomic_io import atomic_write_json

MANIFEST_VERSION = 1


# {"責務":{"_file_sha256":"ファイルの sha256 を 16 進で返す"},
#  "処理":["1MiB ずつ読んでハッシュへ渡す"],
#  "引数":{"path":"ファイルのパス"},"戻り値":{"型":"sha256 の 16 進文字列"},
#  "エラー":{"OSError":"読めない時はそのまま送出する"}}
def _file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# {"責務":{"_check_paths":"paths を検査し、ファイルの実在を確かめて list にして返す"},
#  "引数":{"paths":"ファイルのパスの列"},"戻り値":{"型":"パスの list"},
#  "エラー":{"ValueError":"空・文字列だけが渡された・存在しない・ファイルでない場合"}}
def _check_paths(paths):
    if isinstance(paths, (str, bytes)) or paths is None:
        raise ValueError("paths はパスの列にしてください")
    paths = list(paths)
    if not paths:
        raise ValueError("paths が空です")
    for p in paths:
        if not os.path.isfile(p):
            raise ValueError("ファイルが存在しません: %s" % (p,))
    return paths


# {"責務":{"_combined":"各ファイル digest を整列して一つの digest にする"},
#  "処理":["digest を昇順に並べる","改行でつないで sha256 を取る"],
#  "引数":{"digests":"ファイルごとの sha256 の列"},"戻り値":{"型":"全体 digest の 16 進文字列"},
#  "補足":"整列するので入力順にも、フォルダ内のファイル名にも依らない"}
def _combined(digests):
    return hashlib.sha256("\n".join(sorted(digests)).encode("utf-8")).hexdigest()


# {"責務":{"build_manifest":"入力ファイル・mapping・split の情報から manifest を作る"},
#  "処理":["paths を検査する","ファイルごとに名前・サイズ・sha256 を求め、digest 順に整列する","全体 digest を求める","seed・mapping・split_info を JSON として確かめて入れる"],
#  "引数":{"paths":"入力ファイルのパスの列","mapping":"列の写像（JSON にできる値）","split_seed":"split の seed（整数）","split_info":"split の方式・割合など（JSON にできる値、None 可）"},
#  "戻り値":{"型":"dict（version・sources・digest・mapping・split）"},
#  "エラー":{"ValueError":"paths が不正、seed が整数でない、mapping や split_info が JSON にできない場合"},
#  "補足":"絶対パスは記録せず、ファイル名だけを source 参照とする（環境が変わっても再現できるようにする）"}
def build_manifest(paths, mapping, split_seed, split_info=None):
    paths = _check_paths(paths)
    if isinstance(split_seed, bool) or not isinstance(split_seed, int):
        raise ValueError("split_seed は整数にしてください")
    try:
        json.dumps([mapping, split_info])
    except (TypeError, ValueError) as e:
        raise ValueError("mapping と split_info は JSON にできる値にしてください: %s" % e)
    sources = []
    for p in paths:
        sources.append({"name": os.path.basename(p), "size": os.path.getsize(p), "sha256": _file_sha256(p)})
    sources.sort(key=lambda s: (s["sha256"], s["name"]))  # 入力順に依らない並びにする
    return {
        "version": MANIFEST_VERSION,
        "sources": sources,
        "digest": _combined([s["sha256"] for s in sources]),
        "mapping": mapping,
        "split": {"seed": split_seed, "info": split_info},
    }


# {"責務":{"write_manifest":"manifest を JSON として原子的に保存する"},
#  "引数":{"path":"保存先","manifest":"build_manifest の戻り値"},"戻り値":{"型":"なし"},
#  "副作用":{"ファイル":"path を原子的に置き換える"},
#  "補足":"キーを整列し、同じ manifest なら同じバイト列になる"}
def write_manifest(path, manifest):
    atomic_write_json(path, manifest, indent=2, sort_keys=True, ensure_ascii=False)


# {"責務":{"verify_manifest":"入力ファイル群が manifest の digest と一致するか検査する"},
#  "処理":["paths を検査する","現在の sha256 の集合を求める","manifest に無い・足りない digest と全体 digest の違いを mismatches に集める"],
#  "引数":{"manifest":"記録済みの manifest","paths":"検査する入力ファイルのパスの列"},
#  "戻り値":{"型":"{\"ok\": bool, \"mismatches\": [...]}（各要素は kind・name・sha256 などを持つ dict）"},
#  "エラー":{"ValueError":"paths が不正、または manifest の形が不正な場合"},
#  "補足":"入力順に依らない。内容が変わると changed ではなく missing と unexpected の組で報告する"}
def verify_manifest(manifest, paths):
    paths = _check_paths(paths)
    if not isinstance(manifest, dict) or not isinstance(manifest.get("sources"), list):
        raise ValueError("manifest の形が不正です")
    expected = [(s.get("sha256"), s.get("name")) for s in manifest["sources"]]
    actual = [(_file_sha256(p), os.path.basename(p)) for p in paths]
    mismatches = []
    remaining = list(actual)
    for item in expected:
        hit = next((a for a in remaining if a[0] == item[0]), None)
        if hit is None:
            mismatches.append({"kind": "missing", "name": item[1], "sha256": item[0]})
        else:
            remaining.remove(hit)
    for sha, name in remaining:
        mismatches.append({"kind": "unexpected", "name": name, "sha256": sha})
    if _combined([a[0] for a in actual]) != manifest.get("digest"):
        mismatches.append({"kind": "digest", "name": None, "sha256": _combined([a[0] for a in actual])})
    return {"ok": not mismatches, "mismatches": mismatches}
