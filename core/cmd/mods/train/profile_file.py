# 設定の単独ファイルへの書き出しと取り込み（U1407）。profile.json を一つのファイルとして別の成果物フォルダへ運ぶ。秘密（token）は含めない。
# {"責務":{"module":"成果物の profile.json を指定フォルダへ一つのファイルとして書き出し、指定ファイルを検査して成果物の profile.json へ取り込む"},
#  "処理":["profile_export: profile_store.load_profile で読んで検査し、書き出し先フォルダの profile.json として原子的に書く（既存なら拒否）","profile_import: 指定ファイルを大きさ・JSON・鍵（ALLOWED_KEYS と token 拒否）の順に検査し、成果物の profile.json へ保存する（既存なら拒否）","profile_export_op・profile_import_op: trainer.OPS が登録する op の入口"],
#  "引数":[],"戻り値":[],
#  "副作用":{"ファイル":"profile_export は書き出し先に profile.json を一つ作る。profile_import は成果物フォルダに profile.json を一つ作る。どちらも既存のファイルは上書きしない"},
#  "補足":["保存・検査は profile_store の関数をそのまま使い、検査の基準を二つに分けない","ファイルはリンク・フォルダ・大きすぎるものを拒否する"]}
import json
import os

import atomic_io
import learn_files
import profile_store

# {"責務":{"ProfileFileError":"単独ファイルの持ち運びの誤り（利用者が直せる誤り）を表す。profile_store の誤りを継承し、op の入口で InputError（400）にする"},"引数":{},"戻り値":{},"エラー":"なし"}
class ProfileFileError(profile_store.ProfileStoreError):
    pass


# {"責務":{"_exists_or_link":"書き出し先・取り込み先に既にファイルやリンクがあるかを調べる（あれば上書きしないため拒否する）"},
#  "引数":{"path":"調べるパス"},"戻り値":{"exists":"ファイルかリンクがあれば真"},"エラー":"なし"}
def _exists_or_link(path):
    return os.path.lexists(path)


# {"責務":{"export_profile":"成果物の profile.json を、指定フォルダへ profile.json という一つのファイルとして書き出す"},
#  "処理":["dest（書き出し先のフォルダ）が既存の実フォルダ（リンクでない）であることを確かめる","dest/profile.json が無いことを確かめる（既にあれば拒否する）","profile_store.load_profile で成果物の設定を読み、検査を通す","検査の済んだ辞書を整形した JSON にして atomic_io で書く"],
#  "引数":{"req":"{root, name, dest}。dest は書き出し先のフォルダのパス"},
#  "戻り値":{"result":"{name, file, keys}（書いたファイルのパスと鍵の一覧）"},
#  "副作用":{"ファイル":"dest/profile.json を一つ新しく作る。読むのは成果物の profile.json だけ"},
#  "エラー":{"ProfileFileError":"dest の誤り・既にある・検査の失敗"}}
def export_profile(req):
    if not isinstance(req, dict) or not isinstance(req.get("dest"), str) or not req["dest"].strip():
        raise ProfileFileError("dest は書き出し先のフォルダ（パス）で指定してください")
    dest = req["dest"].strip()
    if os.path.islink(dest) or not os.path.isdir(dest):
        raise ProfileFileError("書き出し先がフォルダとして見つかりません（リンクは扱いません）")
    out = os.path.join(os.path.realpath(dest), profile_store.PROFILE_NAME)
    if _exists_or_link(out):
        raise ProfileFileError("書き出し先に profile.json が既にあります（上書きしません）")
    loaded = profile_store.load_profile({"root": req.get("root"), "name": req.get("name")})
    profile = loaded["profile"]
    data = json.dumps(profile, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False).encode("utf-8")
    if len(data) > profile_store.MAX_BYTES:
        raise ProfileFileError("設定が大きすぎます")
    atomic_io.atomic_write(out, data)
    return {"name": loaded["name"], "file": out, "keys": sorted(profile)}


# {"責務":{"_read_source":"取り込む設定のファイルを読み、大きさと JSON の形を検査して辞書を返す"},
#  "処理":["リンクでない通常のファイルであることを確かめる","MAX_BYTES を超えて読まない（超えれば拒否）","UTF-8 の JSON として読む"],
#  "引数":{"source":"取り込むファイルのパス"},"戻り値":{"profile":"JSON の辞書（鍵の検査はまだ）"},"副作用":"読むだけ",
#  "エラー":{"ProfileFileError":"無い・リンク・大きすぎる・JSON でない"}}
def _read_source(source):
    if os.path.islink(source) or not os.path.isfile(source):
        raise ProfileFileError("取り込むファイルが見つかりません（リンクは扱いません）")
    try:
        with open(source, "rb") as f:
            raw = f.read(profile_store.MAX_BYTES + 1)
    except OSError as exc:
        raise ProfileFileError(f"取り込むファイルを読めません: {exc.strerror}")
    if len(raw) > profile_store.MAX_BYTES:
        raise ProfileFileError("取り込むファイルが大きすぎます")
    try:
        return json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        raise ProfileFileError("取り込むファイルを JSON として読めません")


# {"責務":{"import_profile":"指定の設定ファイルを検査し、成果物フォルダの profile.json として保存する（既存なら拒否）"},
#  "処理":["成果物フォルダ（root と name）を learn_files.artifact_folder で検査する","成果物の profile.json が無いことを確かめる（既にあれば拒否する）","source を _read_source で読む","profile_store._check_profile で鍵と値を検査する（ALLOWED_KEYS・token 拒否）","検査が通ってから profile_store.save_profile で保存する"],
#  "引数":{"req":"{root, name, source}。source は取り込む profile.json のパス"},
#  "戻り値":{"result":"{name, keys}（保存した鍵の一覧）"},
#  "副作用":{"ファイル":"成果物フォルダに profile.json を一つ作る。検査に失敗したら何も作らない"},
#  "エラー":{"ProfileFileError":"source の誤り・既にある・検査の失敗（token・未知の鍵を含む）"}}
def import_profile(req):
    if not isinstance(req, dict) or not isinstance(req.get("source"), str) or not req["source"].strip():
        raise ProfileFileError("source は取り込む profile.json のパスで指定してください")
    _root, folder = learn_files.artifact_folder(req)
    if _exists_or_link(os.path.join(folder, profile_store.PROFILE_NAME)):
        raise ProfileFileError("成果物に profile.json が既にあります（上書きしません）")
    profile = profile_store._check_profile(_read_source(req["source"].strip()))
    return profile_store.save_profile({"root": req.get("root"), "name": req.get("name"), "profile": profile})


# op の入口。誤りは learn_files と同じく trainer.InputError（400）にする。書き出しと取り込みの二つ。
profile_export_op = learn_files._wrap(export_profile)  # 設定の書き出しの op（U1407）。誤りは 400
profile_import_op = learn_files._wrap(import_profile)  # 設定の取り込みの op（U1407）。誤りは 400
