# 設定（資源・時間枠・学習規則）の保存と読込（U1203・O4）。成果物フォルダの profile.json だけを扱い、token は保存しない。
# {"責務":{"module":"設定を成果物フォルダの profile.json に保存し、読込では JSON と鍵を検査する"},
#  "処理":["save_profile: 鍵を検査し（token を含む鍵・未知の鍵は拒否）、profile.json を原子的に書く","load_profile: profile.json を読み、JSON の辞書で未知の鍵が無いかを検査して返す","profile_save_op・profile_load_op: serve_main が登録する op の入口"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"save_profile が成果物フォルダの profile.json を置き換える。load_profile は読むだけ"},
#  "補足":["ブラウザの保存領域は使わない。画面の値（資源・時間枠・学習規則）だけを保存する","token（HF_TOKEN・要求の token・鍵名に token を含むもの）は保存せず、含む時は拒否する"]}
import json
import math
import os

import atomic_io
import learn_files

PROFILE_NAME = "profile.json"  # 成果物フォルダの中の設定ファイルの名前
ALLOWED_KEYS = ("threads", "ram_limit_mb", "nice", "pause", "time_window", "resource_modes", "goal", "device", "precision", "auto_minutes", "lr_mode", "review_preset")  # 保存してよい鍵（資源・時間枠・学習規則）
MAX_BYTES = 64 * 1024  # profile.json の大きさの上限（読込み時にも検査する）


# 設定の誤り（利用者が直せる誤り）を表す。learn_files の誤りを継承し、op の入口で InputError（400）にする。
class ProfileStoreError(learn_files.LearnFilesError):
    pass


# {"責務":{"_has_token_key":"鍵の名前（大文字小文字を問わず）に token を含むかを返す"},"引数":{"key":"鍵の名前"},"戻り値":{"found":"含めば真"},"エラー":"なし"}
def _has_token_key(key):
    return "token" in str(key).lower()


# {"責務":{"_check_value":"値の中の鍵を再帰的に調べ、token を含む鍵と、JSON にできない値・NaN・無限大を拒否する"},
#  "処理":["辞書の鍵が token を含めば拒否する","辞書・リストは中へ下りて調べる","浮動小数の NaN と無限大は拒否する（json の allow_nan=False で ValueError にせず、利用者の 400 の理由にするため）","それ以外は JSON の値（文字列・有限の数・真偽・null）だけを許す"],
#  "引数":{"value":"調べる値"},"戻り値":{"なし":"検査だけをする"},"エラー":{"ProfileStoreError":"token を含む鍵、NaN・無限大、または JSON にできない値"}}
def _check_value(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if _has_token_key(key):
                raise ProfileStoreError("token を含む鍵は保存しません")
            _check_value(item)
    elif isinstance(value, list):
        for item in value:
            _check_value(item)
    elif isinstance(value, float) and not math.isfinite(value):
        # NaN と無限大は JSON の値ではないので、保存も読込も拒否する
        raise ProfileStoreError("NaN と無限大は保存できません")
    elif value is not None and not isinstance(value, (str, int, float, bool)):
        raise ProfileStoreError("設定の値は文字列・数・真偽・null・それらの並びと辞書にしてください")


# {"責務":{"_check_profile":"設定の辞書が、許された鍵だけで、token を含まず、JSON の値だけかを検査する"},
#  "処理":["辞書であることを確かめる","token を含む鍵は拒否する（HF_TOKEN を含む）","ALLOWED_KEYS に無い鍵は拒否する（未知の鍵）","値の中身を _check_value で調べる"],
#  "引数":{"profile":"設定の辞書"},"戻り値":{"profile":"検査を通った辞書（そのまま返す）"},
#  "エラー":{"ProfileStoreError":"辞書でない・token を含む・未知の鍵・値が不正"}}
def _check_profile(profile):
    if not isinstance(profile, dict):
        raise ProfileStoreError("profile は鍵と値の辞書にしてください")
    for key in profile:
        if _has_token_key(key):
            raise ProfileStoreError("token を含む鍵は保存しません")
        if key not in ALLOWED_KEYS:
            raise ProfileStoreError(f"未知の鍵です: {key}（使えるのは {', '.join(ALLOWED_KEYS)}）")
    _check_value(profile)
    return profile


# {"責務":{"_profile_path":"成果物フォルダの profile.json の実パスを、リンクでない通常の場所として返す"},
#  "引数":{"folder":"成果物フォルダの実パス"},"戻り値":{"path":"profile.json のパス"},
#  "エラー":{"ProfileStoreError":"profile.json がリンク、または通常のファイルでない時"}}
def _profile_path(folder):
    path = os.path.join(folder, PROFILE_NAME)
    if os.path.islink(path):
        raise ProfileStoreError("profile.json がリンクのため扱いません")
    return path


# {"責務":{"save_profile":"設定を成果物フォルダの profile.json へ保存する（token と未知の鍵は保存しない）"},
#  "処理":["profile を検査する（_check_profile）","成果物フォルダを learn_files.artifact_folder で検査する","profile.json を JSON（UTF-8・整形）にして atomic_io で原子的に置き換える"],
#  "引数":{"req":"{root, name, profile}"},"戻り値":{"result":"{name, keys}（保存した鍵の一覧）"},
#  "副作用":{"ファイル":"成果物フォルダの profile.json を置き換える"},
#  "エラー":{"ProfileStoreError":"検査の失敗・成果物フォルダの誤り"}}
def save_profile(req):
    if not isinstance(req, dict):
        raise ProfileStoreError("要求は辞書にしてください")
    profile = _check_profile(req.get("profile"))
    _root, folder = learn_files.artifact_folder(req)
    path = _profile_path(folder)
    data = json.dumps(profile, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False).encode("utf-8")
    if len(data) > MAX_BYTES:
        raise ProfileStoreError("設定が大きすぎます")
    atomic_io.atomic_write(path, data)
    return {"name": req["name"].strip(), "keys": sorted(profile)}


# {"責務":{"load_profile":"成果物フォルダの profile.json を読み、検査して返す"},
#  "処理":["成果物フォルダを検査する","profile.json を読む（無ければ拒否。大きさの上限を超えれば拒否）","JSON として読み、辞書で、未知の鍵や token を含まないかを _check_profile で検査する"],
#  "引数":{"req":"{root, name}"},"戻り値":{"result":"{name, profile}"},"副作用":{"ファイル":"読むだけ"},
#  "エラー":{"ProfileStoreError":"無い・大きすぎる・JSON でない・検査の失敗"}}
def load_profile(req):
    _root, folder = learn_files.artifact_folder(req)
    path = _profile_path(folder)
    try:
        with open(path, "rb") as f:
            raw = f.read(MAX_BYTES + 1)
    except FileNotFoundError:
        raise ProfileStoreError("profile.json がありません")
    except OSError as exc:
        raise ProfileStoreError(f"profile.json を読めません: {exc.strerror}")
    if len(raw) > MAX_BYTES:
        raise ProfileStoreError("profile.json が大きすぎます")
    try:
        profile = json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        raise ProfileStoreError("profile.json を JSON として読めません")
    return {"name": req["name"].strip(), "profile": _check_profile(profile)}


# op の入口。誤りは learn_files と同じく trainer.InputError（400）にする。保存と読込の二つ。
profile_save_op = learn_files._wrap(save_profile)  # 設定の保存の op（U1203）。誤りは 400
profile_load_op = learn_files._wrap(load_profile)  # 設定の読込の op（U1203）。誤りは 400
