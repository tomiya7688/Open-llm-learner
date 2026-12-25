#!/usr/bin/env python3
# オープンウェイトのモデルを Hugging Face から取得する（U208）。ファイルの一覧を API から読み、選んだファイルを保存し、sha256 と manifest を残す。
# {"責務":{"module":"Hugging Face のモデルの一覧を読み、指定のファイルだけを取得して検証付きの manifest を書く"},
#  "処理":["接続先の検査（既定は huggingface.co の https。テスト用にループバックの http だけ許す）","API でファイル一覧を読む","パターンに合うファイルを、パス検査のうえ取得する","sha256 と大きさを manifest.json に書く"],
#  "引数":{"repo":"モデルの名前（例: org/name）","out":"保存先の空のフォルダ","revision":"版（既定 main）","include":"取得するパターン（繰り返し可）","base_url":"接続先（テスト用）"},
#  "戻り値":{"exit":"0 は成功、2 は引数や接続の誤り"},
#  "副作用":{"ファイル":"out に取得したファイルと manifest.json を書く","通信":"接続先への HTTPS（HF_TOKEN があれば認証に使うが保存しない）"},
#  "エラー":"接続先・パス・既存ファイルの誤りは終了コード 2"}
import argparse
import fnmatch
import getpass
import hashlib
import time
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

import progress_status  # job_id 付きの取得の進みを保存する（N301）
import run_stop  # 取得の停止要求（N306）

DEFAULT_BASE = "https://huggingface.co"
ALLOWED_HOSTS = {"huggingface.co"}
LOOPBACK = {"127.0.0.1", "localhost"}
CHUNK = 1 << 20
MAX_BYTES = 20 << 30  # 一つのファイルの大きさの上限（20 GiB）
RETRIES = 2  # 一時的な失敗の再試行回数
RETRY_WAIT = 1.0  # 再試行の待ち時間（秒、回数に比例）


# {"責務":{"resolve_base":"取得先の基底 URL を決めて検査し、正規化して返す。指定が無ければ HF_ENDPOINT、それも無ければ既定の huggingface.co を使う"},
#  "処理":["endpoint が None なら HF_ENDPOINT（空なら無視）、それも無ければ既定を使う","文字列であることと、空・空白・制御文字（改行など）を含まないことを確かめる","https で、ホスト名があり、認証情報（@）・クエリ・フラグメントが無いことを確かめる","末尾の / を除いて返す"],
#  "引数":{"endpoint":"取得先の基底 URL（例: https://mirror.example.internal）。無ければ None"},
#  "戻り値":"正規化した基底 URL（https のみ）",
#  "副作用":"環境変数 HF_ENDPOINT を読むだけ（書かない）",
#  "エラー":"http・空・認証情報付き・改行や空白を含む値などは ValueError（入力エラー）"}
def resolve_base(endpoint=None):
    # 処理：指定が無い時だけ環境変数を見る。指定があれば環境変数より優先する
    if endpoint is None:
        endpoint = os.environ.get("HF_ENDPOINT") or None
    if endpoint is None:
        return DEFAULT_BASE
    if not isinstance(endpoint, str) or not endpoint:
        raise ValueError("取得先の URL は空にできません")
    # 空白・制御文字（改行など）を含む値は、URL の一部として解釈させない
    if any(ch.isspace() or ord(ch) < 0x20 or ord(ch) == 0x7F for ch in endpoint):
        raise ValueError("取得先の URL に空白や改行を含めないでください")
    u = urllib.parse.urlparse(endpoint)
    if u.scheme != "https":
        raise ValueError("取得先は https の URL にしてください")
    if not u.hostname:
        raise ValueError("取得先の URL にホスト名がありません")
    if "@" in u.netloc or u.username is not None or u.password is not None:
        raise ValueError("取得先の URL に認証情報（@）を含めないでください")
    if u.query or u.fragment:
        raise ValueError("取得先の URL に ? や # を含めないでください")
    return endpoint.rstrip("/")


# {"責務":{"check_base":"接続先が許された https か、テスト用のループバック http かを検査する"},
#  "引数":{"base":"接続先のURL"},"戻り値":"末尾の / を除いた接続先","エラー":"許されない接続先は ValueError"}
def check_base(base):
    u = urllib.parse.urlparse(base)
    if u.scheme == "http" and u.hostname in LOOPBACK:
        return base.rstrip("/")
    return resolve_base(base)


# {"責務":{"safe_name":"取得するファイル名が、保存先の外へ出ないことを確かめる"},"引数":{"name":"ファイル名"},
#  "戻り値":"同じ名前","エラー":"絶対パスや .. を含む名前は ValueError"}
def safe_name(name):
    parts = name.split("/")
    if not name or name.startswith("/") or any(p in ("", "..", ".") for p in parts) or "\\" in name:
        raise ValueError(f"取得できないファイル名です: {name}")
    return name


# {"責務":{"list_files":"モデルのファイル名の一覧を API から読む"},"引数":{"base":"接続先","repo":"モデル名","revision":"版","token":"認証に使うトークン（無ければ None。保存しない）"},
#  "戻り値":"ファイル名の一覧","エラー":"接続の失敗は ValueError（トークンは伏せる）"}
def list_files(base, repo, revision, token=None):
    url = f"{base}/api/models/{repo}/revision/{revision}"
    obj = json.loads(_get(url, token).decode("utf-8"))
    return [safe_name(s["rfilename"]) for s in obj.get("siblings", [])]


# {"責務":{"_redact":"エラー文などの文字列から、トークンの文字列を伏せる"},
#  "引数":{"text":"伏せる前の文字列","token":"伏せるトークン（無ければ None）"},
#  "戻り値":"トークンを *** に置き換えた文字列"}
def _redact(text, token):
    # 処理：トークンが空でない時だけ、その文字列を *** に置き換える（空の置換で全体が崩れないように）
    if token:
        return text.replace(token, "***")
    return text


# {"責務":{"_get":"接続先から本文を読む（token があれば Authorization に付ける。保存はしない）"},
#  "引数":{"url":"URL","token":"認証に使うトークン（無ければ None）"},"戻り値":"本文のバイト列",
#  "副作用":"通信のみ。トークンはファイル・環境変数・ログに残さない","エラー":"接続の失敗は ValueError（トークンは伏せる）"}
_TOKEN = {"done": False, "value": None}  # 対話で一度だけ入力されたトークン（CLI の main が取得の後に捨てる）


def _token():
    # {"責務":{"_token":"Hugging Face のトークンを決める。HF_TOKEN があればそれを、無く対話できる時は一度だけ尋ねる"},
    #  "処理":["HF_TOKEN があれば使う","無ければ、標準入力が端末の時だけ getpass で尋ねる（入力は表示しない）","一度決めたら、この実行の間は同じ値を返す"],
    #  "戻り値":"トークンの文字列、または無い時は None",
    #  "副作用":"トークンをファイルや環境変数へ保存しない（メモリ上だけ）",
    #  "エラー":"無し（入力が空なら None）"}
    if _TOKEN["done"]:
        return _TOKEN["value"]
    value = os.environ.get("HF_TOKEN") or None
    if value is None and sys.stdin is not None and sys.stdin.isatty():
        value = getpass.getpass("Hugging Face のトークン（Enter でスキップ。保存しません）: ") or None
    _TOKEN["done"], _TOKEN["value"] = True, value
    return value


def _get(url, token=None):
    req = urllib.request.Request(url)
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return resp.read()
    except (urllib.error.URLError, OSError) as exc:
        raise ValueError(_redact(f"接続できません: {exc}", token)) from exc


# {"責務":{"download":"一つのファイルを取得し、sha256 と大きさを返す。通信の一時的な失敗は再試行し、大きさの上限を超えたら拒否する"},
#  "引数":{"base":"接続先","repo":"モデル名","revision":"版","name":"ファイル名","out":"保存先フォルダ","max_bytes":"一つのファイルの大きさの上限（既定 MAX_BYTES）","retries":"一時的な失敗の再試行回数（既定 RETRIES）","sleep":"再試行の待ち時間を測る関数（試験で差し替える）","token":"認証に使うトークン（無ければ None。保存しない）"},
#  "戻り値":{"name":"ファイル名","sha256":"ハッシュ","bytes":"大きさ"},"副作用":{"ファイル":"out にファイルを書く。失敗した時は途中のファイルを消す"},
#  "エラー":"既存ファイル・大きさの超過・再試行の使い切りは ValueError（トークンは伏せる）"}
def download(base, repo, revision, name, out, max_bytes=MAX_BYTES, retries=RETRIES, sleep=time.sleep, token=None):
    dest = os.path.join(out, safe_name(name))
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if os.path.exists(dest):
        raise ValueError(f"既にあります（上書きしない）: {name}")
    url = f"{base}/{repo}/resolve/{revision}/{name}"
    last = None
    with run_stop.run_registered(out):  # 取得を実行中として登録し、POST /ops/stop で止められるようにする（N306）
        for attempt in range(retries + 1):
            try:
                return _download_once(url, name, dest, max_bytes, token)
            except _Transient as exc:
                last = exc
                if attempt < retries:
                    sleep(RETRY_WAIT * (attempt + 1))
    raise ValueError(_redact(f"取得できません（再試行を使い切りました）: {name}: {last}", token))


# {"責務":{"_download_once":"一回の取得を行う。大きさの超過は即座に拒否し、通信の一時的な失敗は _Transient で返す"},
#  "引数":{"url":"取得先","name":"ファイル名","dest":"保存先のパス","max_bytes":"上限","token":"認証に使うトークン（無ければ None）"},
#  "戻り値":{"name":"ファイル名","sha256":"ハッシュ","bytes":"大きさ"},"副作用":{"ファイル":"dest に書く。失敗時は消す"},
#  "エラー":"上限超過は ValueError、通信の一時的な失敗は _Transient（どちらもトークンは伏せる）"}
def _download_once(url, name, dest, max_bytes, token=None):
    h = hashlib.sha256()
    size = 0
    req = urllib.request.Request(url)
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=600) as resp, open(dest, "wb") as f:
            while True:
                if run_stop.stop_requested():  # 停止要求は一塊（チャンク）ごとに見る。途中のファイルは消して止める
                    raise ValueError(f"停止要求で取得を止めました: {name}")
                chunk = resp.read(CHUNK)
                if not chunk:
                    break
                size += len(chunk)
                if size > max_bytes:
                    raise ValueError(f"大きさの上限（{max_bytes} バイト）を超えました: {name}")
                f.write(chunk)
                h.update(chunk)
    except ValueError:
        _remove_partial(dest)
        raise
    except urllib.error.HTTPError as exc:
        _remove_partial(dest)
        if exc.code >= 500:
            raise _Transient(f"HTTP {exc.code}") from exc
        raise ValueError(f"取得できません: {name}: HTTP {exc.code}") from exc
    except (urllib.error.URLError, OSError) as exc:
        _remove_partial(dest)
        raise _Transient(_redact(str(exc), token)) from exc
    return {"name": name, "sha256": h.hexdigest(), "bytes": size}


# {"責務":{"_remove_partial":"失敗した時に途中のファイルを消す"},"引数":{"dest":"保存先のパス"},"副作用":{"ファイル":"dest があれば消す"}}
def _remove_partial(dest):
    if os.path.exists(dest):
        os.remove(dest)


# {"責務":{"_report_progress":"取得の進み（取得済みのファイル数）を progress_status に保存する。job_id が無ければ何もしない"},
#  "処理":["job_id が None なら何もしない","job_id があれば、ファイル数を total として進みの記録を始める","取得の一件ごとに done を更新する"],
#  "引数":{"job_id":"進みを記録する仕事の名前（無ければ None）","total":"取得するファイルの数","done":"いまの取得済みの数（None なら記録を始めるだけ）"},
#  "戻り値":{"型":"なし"},"副作用":{"ファイル":"progress_status の保存先に <job_id>.json を作る・書き換える"},
#  "エラー":"job_id の形が不正な時は progress_status が TypeError か ValueError を投げる"}
def _report_progress(job_id, total, done=None):
    if job_id is None:
        return
    if done is None:
        progress_status.start(job_id, total)
    else:
        progress_status.update(job_id, done)


# {"責務":{"fetch":"パターンに合うファイルを取得し、manifest.json を書く（既存の出力は上書きしない）。トークンは引数で受け、この一回の要求の中だけで使う。job_id があれば取得の進みを保存する"},
#  "引数":{"repo":"モデル名","out":"保存先","revision":"版","include":"パターンの一覧（空なら全部）","base":"接続先","token":"認証に使うトークン（無ければ None。空文字は拒否）","job_id":"進みを記録する仕事の名前（省略可。無ければ進みは保存しない）"},
#  "戻り値":{"manifest":"書いた manifest の内容（トークンは含まない）"},"副作用":{"ファイル":"out にファイルと manifest.json を書く（トークンは書かない）。job_id があれば進みの記録も書く"},
#  "エラー":"接続・パス・既存ファイルの誤りは ValueError。トークンが空・文字列でない時も ValueError。エラー文のトークンは伏せる"}
def fetch(repo, out, revision="main", include=None, base=None, token=None, job_id=None):
    # 処理：トークンを検査し、取得を行う。例外の文字列は伏せてから投げ直す。関数を抜けると token の参照は捨てられる
    if token is not None and (not isinstance(token, str) or not token.strip()):
        raise ValueError("token は空にできません（使わない時は指定しないでください）")
    try:
        return _fetch(repo, out, revision, include, base, token, job_id)
    except ValueError as exc:
        raise ValueError(_redact(str(exc), token)) from None


# {"責務":{"_fetch":"fetch の本体。一覧を読み、ファイルを取得し、manifest を書く。job_id があれば一件ごとに進みを保存する"},
#  "引数":{"repo":"モデル名","out":"保存先","revision":"版","include":"パターン","base":"接続先","token":"認証に使うトークン（無ければ None）","job_id":"進みを記録する仕事の名前（無ければ None）"},
#  "戻り値":{"manifest":"書いた manifest の内容"},"副作用":{"ファイル":"out にファイルと manifest.json を書く"},
#  "エラー":"接続・パス・既存ファイルの誤りは ValueError（伏せる前の文字列）"}
def _fetch(repo, out, revision, include, base, token, job_id=None):
    # 処理：接続先が指定されていれば検査し、無ければ resolve_base（HF_ENDPOINT か既定）で決める
    base = resolve_base() if base is None else check_base(base)
    if not repo or "/" not in repo or repo.startswith("/") or ".." in repo:
        raise ValueError("repo は org/name の形にしてください")
    os.makedirs(out, exist_ok=True)
    names = list_files(base, repo, revision, token)
    if include:
        names = [n for n in names if any(fnmatch.fnmatch(n, p) for p in include)]
    if not names:
        raise ValueError("取得するファイルがありません（パターンを確かめてください）")
    _report_progress(job_id, len(names))  # 取得の件数を記録の始まりとして書く（job_id が無ければ何もしない）
    files = []
    for i, n in enumerate(names, 1):
        files.append(download(base, repo, revision, n, out, token=token))
        _report_progress(job_id, len(names), i)  # 一件取得するごとに進みを更新する
    manifest = {"repo": repo, "revision": revision, "files": files}
    with open(os.path.join(out, "manifest.json"), "x", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2, sort_keys=True)
    return {"manifest": manifest}


# {"責務":{"main":"引数を読んで取得する（終了コード 0 か 2）。トークンは HF_TOKEN か一度の入力で決め、取得の後に捨てる"},"引数":{"argv":"引数の一覧"},"戻り値":"終了コード",
#  "副作用":{"通信":"接続先への HTTPS","ファイル":"out に書く（トークンは書かない）"},"エラー":"誤りは終了コード 2（トークンは伏せる）"}
def main(argv=None):
    p = argparse.ArgumentParser(description="オープンウェイトモデルを Hugging Face から取得する")
    p.add_argument("repo")
    p.add_argument("--out", required=True)
    p.add_argument("--revision", default="main")
    p.add_argument("--include", action="append", default=[])
    p.add_argument("--base-url", default=None, help="テスト用（ループバックの http だけ可）。無ければ HF_ENDPOINT か既定")
    p.add_argument("--endpoint", default=None, help="社内のミラーの https の基底 URL（無ければ HF_ENDPOINT か既定）")
    args = p.parse_args(argv)
    token = None
    try:
        token = _token()
        # --endpoint は https だけ許す。--base-url（テスト用）より優先し、両方無ければ HF_ENDPOINT か既定
        base = resolve_base(args.endpoint) if args.endpoint is not None else args.base_url
        res = fetch(args.repo, args.out, args.revision, args.include, base, token)
    except ValueError as exc:
        print(f"取得できません: {_redact(str(exc), token)}", file=sys.stderr)
        return 2
    finally:
        # 取得が終わったら、対話で入れたトークンを捨てる（メモリ上の値も残さない）
        token = None
        _TOKEN.update(done=False, value=None)
    print(json.dumps({"files": len(res["manifest"]["files"])}, ensure_ascii=False))
    return 0



def model_fetch_op(req):
    # {"責務":{"model_fetch_op":"Go の入口（op: model_fetch）から、オープンウェイトを取得する"},
    #  "引数":{"req":"repo・out・revision（既定 main）・include（任意）・base（任意、ループバックのみ）・token（任意。無ければ HF_TOKEN を使う）"},
    #  "戻り値":{"out":"保存先","files":"取得したファイル数"},
    #  "副作用":{"環境変数":"HF_TOKEN を読むだけ（書かない・保存しない）","通信":"接続先への HTTPS"},
    #  "エラー":"接続先や名前が不正、token が文字列でない・空の時、または保存先に既存のファイルがあれば ValueError（トークンは伏せる）"}
    # 処理：要求に token があればそれを使い、無ければ HF_TOKEN の環境変数から読む。どちらも、この一回の要求の中だけで使い、保存しない
    repo = req.get("repo")
    out = req.get("out")
    if not isinstance(repo, str) or not repo:
        raise ValueError("repo を指定してください")
    # out が無い時は、作業フォルダの fetched/<組織__名前> に保存する（画面からの取得の既定）
    if out is None:
        out = os.path.join("fetched", repo.replace("/", "__"))
    if not isinstance(out, str) or not out:
        raise ValueError("out は空でない文字列にしてください")
    revision = req.get("revision", "main")
    include = req.get("include")
    if include is not None and not (isinstance(include, list) and all(isinstance(p, str) for p in include)):
        raise ValueError("include は文字列の配列にしてください")
    # job_id（任意）は進みの保存名。形が不正なら progress_status が ValueError にする（N301）
    job_id = req.get("job_id")
    # endpoint（任意）は https だけ許す。無ければ base（テスト用）、それも無ければ HF_ENDPOINT か既定
    if req.get("endpoint") is not None:
        base = resolve_base(req["endpoint"])
    else:
        base = req.get("base")
    # 要求の token（キーがあれば）を優先する。文字列でない時は入力エラーにする（値は表示しない）
    if "token" in req and req["token"] is not None:
        token = req["token"]
        if not isinstance(token, str):
            raise ValueError("token は文字列にしてください")
    else:
        # 要求に無い時は環境変数 HF_TOKEN を読む（既定の挙動）
        token = os.environ.get("HF_TOKEN") or None
    # 値はこの変数だけに持ち、取得が終われば関数の終わりで参照が捨てられる（ファイル・ログ・応答には残さない）
    # fetch は {"manifest": ...} を返すので、中身の manifest を取り出す（以前は外側の辞書を読んで KeyError になっていた）
    manifest = fetch(repo, out, revision=revision, include=include, base=base, token=token, job_id=job_id)["manifest"]
    return {"out": out, "files": len(manifest["files"])}


if __name__ == "__main__":
    sys.exit(main())


# {"責務":{"_Transient":"一時的な通信の失敗を表す。再試行の対象"}}
class _Transient(Exception):
    pass
