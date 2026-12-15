# Ollama が使えるかを確かめ、Modelfile からモデルを作る（U3908）。取得・インストールはしない。
import os
import re
import shutil
import subprocess

TIMEOUT_SECONDS = 10  # 1 回の起動の上限（秒）
NAME_PATTERN = re.compile(r"^[a-z0-9][a-z0-9._-]{0,63}$")  # モデル名の許す形（小文字・数字・. _ - のみ、64 文字まで）
MISSING_REASON = "ollama が見つかりません"  # ollama の実行ファイルが無い時の理由（日本語）


# {"責務":{"_first_line":"テキストの最初の空でない行を返す"},
#  "引数":{"text":"標準出力または標準エラーの文字列（None も可）"},
#  "戻り値":{"line":"最初の空でない行の前後の空白を除いた文字列。無ければ空文字"}}
def _first_line(text):
    for raw in (text or "").splitlines():
        line = raw.strip()  # 行の前後の空白を除く
        if line:
            return line
    return ""


# {"責務":{"check_ollama":"ollama が PATH にあるかを見て、あれば --version を 10 秒以内に実行して版を返す"},
#  "処理":["which で ollama を探す。無ければ実行せず、理由を付けて返す","あれば ollama --version を時限付きで実行する","終了コード 0 なら標準出力の最初の行を version にする","終了コードが 0 以外なら標準エラーの最初の行を reason にする"],
#  "引数":{"which":"実行ファイルを探す関数（既定は shutil.which）","run":"外部コマンドを実行する関数（既定は subprocess.run）"},
#  "戻り値":{"result":"{available: 真偽値, version: 文字列（使える時）, reason: 文字列（使えない時）}"},
#  "副作用":{"プロセス":"ollama --version を 1 回起動する（ollama が見つかった時だけ）"},
#  "エラー":{"subprocess.TimeoutExpired":"10 秒を超えた時は呼び出し側へ返す","OSError":"起動できない時は呼び出し側へ返す"},
#  "補足":["ollama が無い時は run を呼ばない","取得やインストールはしない"]}
def check_ollama(which=shutil.which, run=subprocess.run):
    if not which("ollama"):  # PATH に ollama が無い
        return {"available": False, "reason": MISSING_REASON}
    proc = run(
        ["ollama", "--version"],
        capture_output=True,
        text=True,
        timeout=TIMEOUT_SECONDS,
    )
    if proc.returncode != 0:
        return {"available": False, "reason": _first_line(proc.stderr)}
    return {"available": True, "version": _first_line(proc.stdout)}


# {"責務":{"create_model":"Modelfile から ollama にモデルを作る（ollama create）"},
#  "処理":["name が ^[a-z0-9][a-z0-9._-]{0,63}$ に合うかを確かめ、合わなければ ValueError","modelfile_path が存在するかを確かめ、無ければ ValueError","ollama create name -f modelfile_path を実行する","終了コードが 0 なら created を true にする"],
#  "引数":{"name":"作るモデルの名前","modelfile_path":"Modelfile のパス","run":"外部コマンドを実行する関数（既定は subprocess.run）"},
#  "戻り値":{"result":"{created: 真偽値, name: 文字列（作れた時）, reason: 文字列（作れなかった時）}"},
#  "副作用":{"プロセス":"ollama create を 1 回起動する（検査を通った時だけ）","ファイル":"ollama が登録する（ローカルのモデル一覧に入る）"},
#  "エラー":{"ValueError":"名前の形または Modelfile の存在が合わない時（実行しない）"},
#  "補足":["検査に通らない入力では run を呼ばない"]}
def create_model(name, modelfile_path, run=subprocess.run):
    if not isinstance(name, str) or not NAME_PATTERN.match(name):
        raise ValueError("モデル名の形が正しくありません: 小文字・数字・. _ - のみで、先頭は小文字か数字、64 文字以内にしてください")
    if not os.path.exists(modelfile_path):
        raise ValueError("Modelfile が見つかりません: " + str(modelfile_path))
    proc = run(
        ["ollama", "create", name, "-f", modelfile_path],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        return {"created": False, "reason": _first_line(proc.stderr)}
    return {"created": True, "name": name}
