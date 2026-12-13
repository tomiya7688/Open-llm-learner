# llama.cpp が使えるかを確かめる op（U941）。取得・インストールはしない。見つからない時は導入の手順を返す。
# {"責務":{"module":"LLAMA_CPP_BIN か PATH 上の llama-cli（無ければ main）を探し、--version（無ければ --help）が終了コード 0 で返るかを確かめる"},
#  "処理":["探索: LLAMA_CPP_BIN、無ければ PATH の llama-cli、無ければ main","実行: 見つけた実行ファイルを 10 秒の時限で起動する","判定: 終了コード 0 なら使える。例外・時間切れは使えないとして hint に変える","llama_cpp_check_op: trainer.OPS の入口"],
#  "引数":[],"戻り値":[],"副作用":{"プロセス":"見つけた実行ファイルを --version・--help で起動する（取得やインストールはしない）"},
#  "補足":["確かめるのは利用者の環境の実行ファイルだけ。ネットワークへは出ない","結果は {available, path, version, hint} の 1 つの辞書"]}
import os
import shutil
import subprocess

ENV_NAME = "LLAMA_CPP_BIN"  # 実行ファイルの場所を指定する環境変数
CANDIDATE_NAMES = ("llama-cli", "main")  # PATH から探す実行ファイル名（この順）
TIMEOUT_SECONDS = 10  # 1 回の起動の上限（秒）
PROBE_ARGS = (["--version"], ["--help"])  # 使えるかの確かめ方（この順に試す）
MAX_VERSION_LEN = 200  # version の表示上限（文字）

HINT_OK = "llama.cpp は使えます。次は、学習結果の GGUF を llama-cli で読めるかを確かめてください。"  # 使えた時の次の手順
HINT_INSTALL = (
    "llama.cpp が見つかりません。次の手順で利用者が取得して build してください: "
    "(1) llama.cpp を git clone する (2) cmake で build し llama-cli を作る "
    "(3) 作った llama-cli の場所を環境変数 LLAMA_CPP_BIN に設定するか PATH に通す "
    "(4) もう一度この確認を実行する。アプリの llama_cpp_setup は mode: plan で手順を確かめられます。"
)  # 見つからない時の導入の手順（日本語）
HINT_BAD_PATH = "環境変数 LLAMA_CPP_BIN が指す先の実行ファイルが見つかりません。パスを直すか、llama-cli を PATH に通してください。"  # 指定先が無い時
HINT_TIMEOUT = "llama.cpp の起動が 10 秒以内に終わりませんでした。実行ファイルが正しい build か確かめてください。"  # 時間切れの時
HINT_FAILED = "llama.cpp の実行に失敗しました。実行ファイルを作り直し、--version で動くかを手で確かめてください。"  # 終了コードが 0 でない時


# {"責務":{"_find_binary":"確認する実行ファイルの場所を探す"},
#  "処理":["LLAMA_CPP_BIN が空でなければ、その値を返す（存在の確認は呼び出し側）","無ければ PATH の llama-cli、無ければ main を探す"],
#  "戻り値":{"path":"見つかった場所（文字列）。無ければ None","explicit":"環境変数で指定されたかの真偽値"}}
def _find_binary():
    env_value = os.environ.get(ENV_NAME, "").strip()  # 環境変数の値（前後の空白は除く）
    if env_value:
        return (shutil.which(env_value) or env_value), True  # 名前だけの指定は PATH から解決する
    for name in CANDIDATE_NAMES:
        found = shutil.which(name)  # PATH 上の実行ファイル
        if found:
            return found, False
    return None, False


# {"責務":{"_first_line":"出力の最初の空でない行を、表示の上限までの文字列にする"},"引数":{"text":"標準出力または標準エラーの文字列"},
#  "戻り値":{"line":"最初の空でない行（無ければ None）"}}
def _first_line(text):
    for raw in (text or "").splitlines():
        line = raw.strip()  # 行の前後の空白を除く
        if line:
            return line[:MAX_VERSION_LEN]
    return None


# {"責務":{"_probe":"実行ファイルを --version、無ければ --help で 10 秒以内に起動し、終了コード 0 で返るかを確かめる"},
#  "処理":["PROBE_ARGS を順に試す","終了コード 0 の最初の試行で、使えるとして version を取る（--help のときは None）","時間切れ・起動失敗は例外のまま上へ返す"],
#  "引数":{"path":"実行ファイルのパス"},
#  "戻り値":{"ok":"終了コード 0 で返ったかの真偽値","version":"--version の最初の行（無ければ None）","code":"最後の終了コード"},
#  "副作用":{"プロセス":"実行ファイルを --version・--help で起動する"},"エラー":{"subprocess.TimeoutExpired":"時限を超えた時","OSError":"起動できない時（権限・形式の誤り）"}}
def _probe(path):
    last_code = None  # 最後に観測した終了コード
    for args in PROBE_ARGS:
        proc = subprocess.run(
            [path] + args,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=TIMEOUT_SECONDS,
            check=False,
        )
        last_code = proc.returncode
        if proc.returncode == 0:
            version = None  # --help で通った時は版を取らない
            if args == ["--version"]:
                version = _first_line(proc.stdout) or _first_line(proc.stderr)
            return {"ok": True, "version": version, "code": 0}
    return {"ok": False, "version": None, "code": last_code}


# {"責務":{"check":"llama.cpp が使えるかを確かめ、結果を 1 つの辞書にする"},
#  "処理":["_find_binary で場所を探す","無ければ導入の手順を hint にして返す（起動しない）","指定先が実行できなければ、その旨を hint にして返す","_probe で確かめ、結果を組み立てる。例外は hint に変える"],
#  "戻り値":{"result":"{available: 真偽値, path: 文字列 or None, version: 文字列 or None, hint: 日本語の次にやること}"},
#  "副作用":{"プロセス":"見つかった実行ファイルを --version・--help で起動する"}}
def check():
    path, explicit = _find_binary()
    if path is None:
        return {"available": False, "path": None, "version": None, "hint": HINT_INSTALL}
    if not os.path.isfile(path) or not os.access(path, os.X_OK):
        if explicit:
            return {"available": False, "path": None, "version": None, "hint": HINT_BAD_PATH}
        return {"available": False, "path": None, "version": None, "hint": HINT_INSTALL}
    try:
        probed = _probe(path)
    except subprocess.TimeoutExpired:
        return {"available": False, "path": path, "version": None, "hint": HINT_TIMEOUT}
    except Exception:  # 起動の失敗は利用者へ次の手順として返す（例外は外へ出さない）
        return {"available": False, "path": path, "version": None, "hint": HINT_FAILED}
    if not probed["ok"]:
        return {"available": False, "path": path, "version": None, "hint": HINT_FAILED}
    return {"available": True, "path": path, "version": probed["version"], "hint": HINT_OK}


# {"責務":{"llama_cpp_check_op":"op の入口。確認の結果を返す。入力は使わない（空の要求でも可）"},
#  "引数":{"req":"{op}（他の項目は読まない）"},"戻り値":{"result":"check の結果"}}
def llama_cpp_check_op(req):
    return check()
