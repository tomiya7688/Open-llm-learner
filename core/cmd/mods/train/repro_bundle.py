# 実験の再現用の設定の書き出しと読込（U1308）。学習の要求（既存の train の要求の形）と、乱数の種・版を一つの JSON に書き、同じ要求に戻す。
# {"責務":{"module":"学習の要求を再現用のファイルに書き出し、そのファイルを同じ要求に戻す"},
#  "処理":["build_bundle: 要求からトークンと秘密の値を除き、乱数の種と版を添えた辞書を作る","write_repro_bundle: 辞書を原子的に JSON として書く","read_repro_bundle: JSON を読み、形式・版・種・秘密の無さを検査して要求を返す"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"write_repro_bundle だけが指定の JSON を置き換える。読込は読むだけ"},
#  "補足":["要求の形は trainer.train の要求（キーと値）をそのまま使い、新しい形式の要求は作らない","版は要求の version の値を使う。無ければ「不明」"]}
import json

import atomic_io

FORMAT = "oll-repro-bundle"  # 再現用ファイルの形式の名前
FORMAT_VERSION = 1  # 再現用ファイルの形式の版（この形式を変えたら上げる）
UNKNOWN_VERSION = "不明"  # 要求に版が無い時の表示
DEFAULT_SEED = 0  # 要求に seed が無い時に学習が使う値（trainer.DEFAULTS["seed"] と同じ）
MAX_BYTES = 1024 * 1024  # 再現用ファイルの大きさの上限（読込み時にも検査する）
SECRET_WORDS = ("token", "secret", "password", "api_key", "apikey")  # 鍵の名前にこれを含むものは秘密として書かない


# 再現用ファイルの誤り（壊れた・形式が違う・秘密を含む等）を表す。読込の入口で利用者へ理由を返す。
class ReproBundleError(ValueError):
    pass


# {"責務":{"_is_secret_key":"鍵の名前（大文字小文字を問わず）が秘密を表すかを返す"},
#  "引数":{"key":"鍵の名前"},"戻り値":{"found":"秘密を表せば真"},"エラー":"なし"}
def _is_secret_key(key):
    lowered = str(key).lower()
    return any(word in lowered for word in SECRET_WORDS)


# {"責務":{"_strip_secrets":"値の中から秘密を表す鍵を再帰的に除いた新しい値を返す"},
#  "処理":["辞書は秘密の鍵を除き、残りの値を再帰的に処理する","リストは各要素を再帰的に処理する","それ以外の値はそのまま返す"],
#  "引数":{"value":"調べる値（要求の一部）"},"戻り値":{"value":"秘密を除いた新しい値（元は変えない）"},"エラー":"なし"}
def _strip_secrets(value):
    if isinstance(value, dict):
        return {k: _strip_secrets(v) for k, v in value.items() if not _is_secret_key(k)}
    if isinstance(value, list):
        return [_strip_secrets(v) for v in value]
    return value


# {"責務":{"_version_of":"要求の版を文字列で返す。無ければ不明"},
#  "処理":["要求の version が空でない文字列か整数なら、その文字列を返す","それ以外は「不明」を返す"],
#  "引数":{"req":"学習の要求（辞書）"},"戻り値":{"version":"版の文字列"},"エラー":"なし"}
def _version_of(req):
    raw = req.get("version")
    if isinstance(raw, bool):  # 真偽値は版として扱わない
        return UNKNOWN_VERSION
    if isinstance(raw, int):
        return str(raw)
    if isinstance(raw, str) and raw.strip():
        return raw.strip()
    return UNKNOWN_VERSION


# {"責務":{"build_bundle":"学習の要求から再現用の辞書を作る（秘密を除き、乱数の種と版を添える）"},
#  "処理":["要求が辞書であることを確かめる","要求から秘密を表す鍵を除く","seed（無ければ DEFAULT_SEED）と版（_version_of）を添える"],
#  "引数":{"req":"学習の要求（辞書。train と同じ形）"},
#  "戻り値":{"bundle":"{format, format_version, version, seed, request} の辞書"},
#  "エラー":{"ReproBundleError":"要求が辞書でない、または seed が整数でない"}}
def build_bundle(req):
    if not isinstance(req, dict):
        raise ReproBundleError("要求は辞書にしてください")
    seed = req.get("seed", DEFAULT_SEED)
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ReproBundleError("seed は整数にしてください")
    return {
        "format": FORMAT,
        "format_version": FORMAT_VERSION,
        "version": _version_of(req),
        "seed": seed,
        "request": _strip_secrets(req),
    }


# {"責務":{"write_repro_bundle":"学習の要求を再現用の JSON ファイルへ原子的に書く"},
#  "処理":["build_bundle で辞書を作る","UTF-8・整形・鍵の順を固定した JSON として atomic_io で置き換える"],
#  "引数":{"req":"学習の要求（辞書）","path":"書き出し先のファイルのパス"},
#  "戻り値":{"bundle":"書いた辞書"},
#  "副作用":{"ファイル":"path の JSON を置き換える"},
#  "エラー":{"ReproBundleError":"要求の誤り（build_bundle と同じ）"}}
def write_repro_bundle(req, path):
    bundle = build_bundle(req)
    atomic_io.atomic_write_json(path, bundle, indent=2, sort_keys=True, ensure_ascii=False)
    return bundle


# {"責務":{"_check_bundle":"読み込んだ辞書が、この形式の版と種を持ち、秘密を含まないかを検査する"},
#  "処理":["形式の名前と版を確かめる","request が辞書で、seed が request の seed（無ければ既定値）と一致するかを確かめる","request に秘密を表す鍵が無いかを確かめる"],
#  "引数":{"bundle":"JSON から読んだ辞書"},"戻り値":{"request":"検査を通った要求"},
#  "エラー":{"ReproBundleError":"形式・版・種・要求の形が合わない、または秘密を含む"}}
def _check_bundle(bundle):
    if not isinstance(bundle, dict) or bundle.get("format") != FORMAT:
        raise ReproBundleError("再現用のファイルの形式が違います")
    if bundle.get("format_version") != FORMAT_VERSION:
        raise ReproBundleError("再現用のファイルの形式の版が対応していません")
    req = bundle.get("request")
    if not isinstance(req, dict):
        raise ReproBundleError("要求が辞書ではありません")
    expected_seed = req.get("seed", DEFAULT_SEED)
    if bundle.get("seed") != expected_seed or isinstance(bundle.get("seed"), bool):
        raise ReproBundleError("乱数の種が要求と一致しません")
    if _strip_secrets(req) != req:
        raise ReproBundleError("秘密を含むため読み込めません")
    return req


# {"責務":{"read_repro_bundle":"再現用の JSON ファイルを読み、検査してから元の学習の要求を返す"},
#  "処理":["ファイルを大きさの上限まで読む（無い・読めない時は誤り）","JSON として読む（壊れていれば誤り）","_check_bundle で検査し、request を返す"],
#  "引数":{"path":"読むファイルのパス"},"戻り値":{"req":"書き出した時と同じ学習の要求（辞書）"},
#  "副作用":{"ファイル":"読むだけ"},
#  "エラー":{"ReproBundleError":"無い・読めない・大きすぎる・JSON でない・形式や版や種が合わない・秘密を含む"}}
def read_repro_bundle(path):
    try:
        with open(path, "rb") as f:
            raw = f.read(MAX_BYTES + 1)
    except FileNotFoundError:
        raise ReproBundleError("再現用のファイルがありません")
    except OSError as exc:
        raise ReproBundleError(f"再現用のファイルを読めません: {exc.strerror}")
    if len(raw) > MAX_BYTES:
        raise ReproBundleError("再現用のファイルが大きすぎます")
    try:
        bundle = json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        raise ReproBundleError("再現用のファイルを JSON として読めません")
    return _check_bundle(bundle)
