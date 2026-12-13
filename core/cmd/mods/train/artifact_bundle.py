# 成果物の持ち運び（U1204・O6）。書き出しは全ファイルと manifest を一つのフォルダにまとめ、取り込みは sha256 を確かめてから置く。
# {"責務":{"module":"成果物フォルダを bundle フォルダへ書き出し、bundle フォルダを sha256 の検査の後に成果物の置き場へ取り込む"},
#  "処理":["export_bundle: 成果物の全ファイルを新しいフォルダへコピーし、bundle_manifest.json（path・size・sha256）を書く","import_bundle: manifest と全ファイルを検査し、一つでも合わなければ何も置かず拒否する。合えば一時フォルダへ書いてから改名する","bundle_export_op・bundle_import_op: serve_main が登録する op の入口"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"export_bundle は新しいフォルダを作る。import_bundle は成果物の置き場に新しいフォルダを一つ置く。失敗時は作りかけを消す"},
#  "補足":["書き出し先・取り込み先は既存のものを上書きしない","シンボリックリンク・絶対パス・.. を含む項目・一覧に無い余分なファイルは拒否する"]}
import hashlib
import json
import os
import shutil
import tempfile

import atomic_io
import learn_files

BUNDLE_MANIFEST = "bundle_manifest.json"  # 持ち運びの一覧ファイル（成果物の中に同名があれば書き出しを拒否する）
BUNDLE_FORMAT = "oll-bundle-1"  # manifest の形式の印
MAX_FILES = 10000  # 一つの成果物に含めるファイル数の上限
CHUNK = 1024 * 1024  # 読み書きの単位（バイト）


# 持ち運びの誤り（利用者が直せる誤り）を表す。learn_files の誤りを継承し、op の入口で InputError（400）にする。
class BundleError(learn_files.LearnFilesError):
    pass


# {"責務":{"_rel_ok":"bundle の中の相対パスの形を検査する（絶対パス・.・..・空の区間・バックスラッシュ・NUL を拒否）"},
#  "引数":{"rel":"相対パス（/ 区切り）"},"戻り値":{"ok":"形が正しければ真"},"エラー":"なし"}
def _rel_ok(rel):
    if not isinstance(rel, str) or not rel or "\0" in rel or "\\" in rel or os.path.isabs(rel):
        return False
    return all(p not in ("", ".", "..") for p in rel.split("/"))


# {"責務":{"_hash_stream":"ファイルを読みながら sha256 を求め、バイト数と合わせて返す"},
#  "引数":{"src":"読む元のファイルのパス"},"戻り値":{"digest":"sha256（16 進）","size":"バイト数"},"副作用":{"ファイル":"読むだけ"}}
def _hash_stream(src):
    h = hashlib.sha256()
    size = 0
    with open(src, "rb") as f:
        while True:
            chunk = f.read(CHUNK)
            if not chunk:
                break
            h.update(chunk)
            size += len(chunk)
    return h.hexdigest(), size


# {"責務":{"_collect_files":"成果物フォルダの中の通常ファイルの相対パスを、リンクを拒否して集める"},
#  "処理":["os.walk で下り、リンクは拒否する","相対パスを / 区切りにして並べる","MAX_FILES を超えたら拒否する"],
#  "引数":{"folder":"成果物フォルダの実パス"},"戻り値":{"rels":"並べた相対パスのリスト"},"エラー":{"BundleError":"リンク・件数の超過"}}
def _collect_files(folder):
    rels = []
    for base, dirs, files in os.walk(folder):
        for name in dirs + files:
            full = os.path.join(base, name)
            if os.path.islink(full):
                raise BundleError("リンクを含む成果物は持ち運べません")
        for name in files:
            rel = os.path.relpath(os.path.join(base, name), folder).replace(os.sep, "/")
            rels.append(rel)
            if len(rels) > MAX_FILES:
                raise BundleError(f"ファイル数が上限（{MAX_FILES}）を超えています")
    return sorted(rels)


# {"責務":{"export_bundle":"成果物の全ファイルと bundle_manifest.json を、新しいフォルダ（dest）へまとめて書き出す"},
#  "処理":["成果物フォルダを検査する（learn_files.artifact_folder）","dest は存在しないこと・成果物の中に無いことを確かめる","全ファイルを dest へコピーしながら sha256 と大きさを求める","manifest を atomic_io で書く。途中で失敗したら dest を消す"],
#  "引数":{"req":"{root, name, dest}"},"戻り値":{"result":"{name, count, bytes}"},
#  "副作用":{"ファイル":"dest という新しいフォルダを作り、中へ書く。失敗時は作りかけを消す"},
#  "エラー":{"BundleError":"dest が既にある・成果物の中を指す・リンクを含む・成果物に同名の manifest がある時"}}
def export_bundle(req):
    if not isinstance(req, dict) or not isinstance(req.get("dest"), str) or not req["dest"].strip():
        raise BundleError("dest は書き出し先のフォルダの名前（パス）で指定してください")
    _root, folder = learn_files.artifact_folder(req)
    dest = os.path.abspath(req["dest"].strip())
    if os.path.lexists(dest):
        raise BundleError("書き出し先が既にあります（上書きしません）")
    if os.path.realpath(os.path.dirname(dest)) == folder or os.path.realpath(os.path.dirname(dest)).startswith(folder + os.sep):
        raise BundleError("書き出し先を成果物の中にはできません")
    if not os.path.isdir(os.path.dirname(dest)):
        raise BundleError("書き出し先の親フォルダがありません")
    if os.path.lexists(os.path.join(folder, BUNDLE_MANIFEST)):
        raise BundleError(f"成果物の中に {BUNDLE_MANIFEST} があるため書き出せません")
    rels = _collect_files(folder)
    os.mkdir(dest)
    try:
        entries = []
        for rel in rels:
            src = os.path.join(folder, rel)
            out = os.path.join(dest, rel)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            shutil.copyfile(src, out)
            digest, size = _hash_stream(out)
            entries.append({"path": rel, "size": size, "sha256": digest})
        manifest = {"format": BUNDLE_FORMAT, "name": req["name"].strip(), "files": entries}
        atomic_io.atomic_write_json(os.path.join(dest, BUNDLE_MANIFEST), manifest, indent=2, sort_keys=True, ensure_ascii=False)
    except BaseException:
        shutil.rmtree(dest, ignore_errors=True)
        raise
    return {"name": req["name"].strip(), "count": len(entries), "bytes": sum(e["size"] for e in entries)}


# {"責務":{"_read_manifest":"bundle フォルダの manifest を読み、形（format・files の項目）を検査する"},
#  "処理":["bundle_manifest.json を読む（無ければ拒否。大きさは MAX_FILES に合わせて上限を設ける）","format が BUNDLE_FORMAT であることを確かめる","各項目が path・size・sha256 だけを持ち、形が正しいことを確かめる。path は重複を拒否する"],
#  "引数":{"bundle":"bundle フォルダの実パス"},"戻り値":{"entries":"検査を通った項目のリスト"},"副作用":{"ファイル":"読むだけ"},
#  "エラー":{"BundleError":"manifest が無い・JSON でない・形が不正"}}
def _read_manifest(bundle):
    path = os.path.join(bundle, BUNDLE_MANIFEST)
    if os.path.islink(path) or not os.path.isfile(path):
        raise BundleError("bundle_manifest.json がありません")
    try:
        with open(path, "rb") as f:
            manifest = json.loads(f.read(MAX_FILES * 512).decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        raise BundleError("bundle_manifest.json を JSON として読めません（または大きすぎます）")
    if not isinstance(manifest, dict) or manifest.get("format") != BUNDLE_FORMAT or not isinstance(manifest.get("files"), list):
        raise BundleError("bundle_manifest.json の形式が正しくありません")
    seen = set()
    for item in manifest["files"]:
        if not isinstance(item, dict) or set(item) != {"path", "size", "sha256"}:
            raise BundleError("manifest の項目は path・size・sha256 だけにしてください")
        if not _rel_ok(item["path"]) or item["path"] in seen:
            raise BundleError("manifest の path が不正、または重複しています")
        if isinstance(item["size"], bool) or not isinstance(item["size"], int) or item["size"] < 0:
            raise BundleError("manifest の size が不正です")
        if not isinstance(item["sha256"], str) or len(item["sha256"]) != 64:
            raise BundleError("manifest の sha256 が不正です")
        seen.add(item["path"])
    if len(seen) > MAX_FILES:
        raise BundleError(f"ファイル数が上限（{MAX_FILES}）を超えています")
    return manifest["files"]


# {"責務":{"import_bundle":"bundle フォルダを、manifest の sha256 を一つずつ確かめてから成果物の置き場へ取り込む"},
#  "処理":["bundle と成果物の置き場（root）・取り込み先の名前を検査する。取り込み先が既にあれば拒否する","manifest を読み、bundle の中の実ファイルが一覧と一対一で一致するかを確かめる","全ファイルの大きさと sha256 を確かめる。一つでも合わなければ何も置かず拒否する","検査が全部通ってから root の中の一時フォルダへ書き、改名して置く（途中で失敗したら一時フォルダを消す）"],
#  "引数":{"req":"{bundle, root, name}"},"戻り値":{"result":"{name, count, bytes}"},
#  "副作用":{"ファイル":"root の中に name のフォルダを一つ置く。失敗時は何も残さない"},
#  "エラー":{"BundleError":"manifest の誤り・sha256 の不一致・余分なファイル・取り込み先が既にある時"}}
def import_bundle(req):
    if not isinstance(req, dict) or not isinstance(req.get("bundle"), str) or not req["bundle"].strip():
        raise BundleError("bundle は持ち運びのフォルダ（パス）で指定してください")
    bundle = os.path.realpath(req["bundle"].strip())
    if os.path.islink(req["bundle"].strip()) or not os.path.isdir(bundle):
        raise BundleError("bundle がフォルダとして見つかりません")
    root = learn_files._root_of(req)
    name = learn_files.check_name(req.get("name"))
    target = os.path.join(root, name)
    if os.path.lexists(target):
        raise BundleError("取り込み先が既にあります（上書きしません）")
    entries = _read_manifest(bundle)
    listed = {item["path"] for item in entries}
    actual = [r for r in _collect_files(bundle) if r != BUNDLE_MANIFEST]
    if set(actual) != listed:
        raise BundleError("bundle の中のファイルと manifest の一覧が一致しません")
    for item in entries:
        digest, size = _hash_stream(os.path.join(bundle, item["path"]))
        if size != item["size"] or digest != item["sha256"]:
            raise BundleError(f"sha256 が一致しません（何も置きません）: {item['path']}")
    stage = tempfile.mkdtemp(dir=root, prefix=".import-")
    try:
        for item in entries:
            out = os.path.join(stage, item["path"])
            os.makedirs(os.path.dirname(out), exist_ok=True)
            shutil.copyfile(os.path.join(bundle, item["path"]), out)
            digest, size = _hash_stream(out)
            if size != item["size"] or digest != item["sha256"]:
                raise BundleError(f"書込み後の sha256 が一致しません: {item['path']}")
        os.chmod(stage, 0o777 & ~_umask())
        os.rename(stage, target)
    except BaseException:
        shutil.rmtree(stage, ignore_errors=True)
        raise
    return {"name": name, "count": len(entries), "bytes": sum(e["size"] for e in entries)}


# {"責務":{"_umask":"現在の umask を読む（一時フォルダの権限を通常のフォルダと同じにするため）"},"戻り値":{"mask":"整数の umask"}}
def _umask():
    old = os.umask(0)
    os.umask(old)
    return old


# op の入口。誤りは InputError（400）にする（learn_files と同じ）。書き出しと取り込みの二つ。
bundle_export_op = learn_files._wrap(export_bundle)
bundle_import_op = learn_files._wrap(import_bundle)
