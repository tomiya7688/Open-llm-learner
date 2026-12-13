# Ollama への取り込みの案内と確認（U951）。書き出した Modelfile を ollama create で取り込む 1 行の案内を返す。コマンドは実行しない。
# {"責務":{"module":"PATH 上の ollama の有無を確かめ、書き出した Modelfile を利用者が ollama create で取り込むための 1 行の案内を作る"},
#  "処理":["Modelfile が無ければ、書き出しを促す hint を返す（ollama の確認はしても、取り込みの案内は作らない）","ollama の実行ファイルを探す（無ければ公式の案内に従う hint）","Modelfile のパスから ollama create の 1 行を作る"],
#  "引数":{"modelfile":"書き出した Modelfile のパス","search_path":"ollama を探すパス（試験用。省略時は PATH）"},
#  "戻り値":{"ollama_found":"ollama が見つかったかの真偽値","create_command":"ollama create の 1 行（Modelfile が無い時は空文字）","hint":"日本語の次にやること"},
#  "副作用":{"プロセス":"なし（ollama は起動しない。探すだけ）","ファイル":"なし"},
#  "補足":["アプリは ollama をインストールも実行もしない。利用者が案内に従って行う","結果は {ollama_found, create_command, hint} の 1 つの辞書"]}
import os
import re
import shlex
import shutil

OLLAMA_NAME = "ollama"  # 探す実行ファイルの名前
DEFAULT_MODEL_NAME = "open-llm-learner"  # 取り込み後の名前の既定値

HINT_MISSING_MODELFILE = (
    "Modelfile が見つかりません。先に書き出し（runtime_export で target を ollama にする）を行い、"
    "できた Modelfile のパスを指定して、もう一度この手順を実行してください。"
)  # Modelfile が無い時（書き出しを促す）
HINT_NO_OLLAMA = (
    "ollama が見つかりません。Ollama の公式の案内に従ってください。導入の後、もう一度この確認を実行してください。"
)  # ollama が無い時（導入の案内。入手先は書かない）
HINT_READY = (
    "ollama が見つかりました。create_command の 1 行を、利用者の端末で実行してください。"
    "アプリはこのコマンドを実行しません。"
)  # 取り込みの案内（ollama が有る時）


# {"責務":{"_model_name":"Modelfile のあるフォルダ名から、ollama に渡す取り込み後の名前を作る"},
#  "引数":{"modelfile":"Modelfile のパス"},"戻り値":"名前（小文字の英数・ハイフン・下線・ドットだけ。空なら既定の名前）","エラー":"なし"}
def _model_name(modelfile):
    folder = os.path.basename(os.path.dirname(os.path.abspath(modelfile)))  # Modelfile のあるフォルダ名
    name = re.sub(r"[^a-z0-9_.-]+", "-", folder.lower()).strip(".-")  # ollama が扱いやすい形へ直す
    return name or DEFAULT_MODEL_NAME


# {"責務":{"_find_ollama":"PATH（または search_path）から ollama の実行ファイルを探す"},
#  "引数":{"search_path":"探すパス（None なら PATH）"},"戻り値":"見つかった実行ファイルのパス。無ければ None","エラー":"なし"}
def _find_ollama(search_path):
    return shutil.which(OLLAMA_NAME, path=search_path)


# {"責務":{"runtime_install":"書き出した Modelfile の取り込みの案内と、ollama の確認を 1 つの辞書にする"},
#  "処理":["modelfile が無ければ、書き出しを促す hint を返す（create_command は空）","_find_ollama で ollama を探す（起動はしない）","ollama が無ければ導入の案内を hint にする","取り込みの 1 行（ollama create NAME -f PATH）を作る"],
#  "引数":{"modelfile":"書き出した Modelfile のパス","search_path":"ollama を探すパス（試験用。None なら PATH）"},
#  "戻り値":{"result":"{ollama_found: 真偽値, create_command: 文字列, hint: 日本語}"},
#  "副作用":{"ファイル":"なし"},"エラー":"なし（ファイルが無いのは hint で返す）"}
def runtime_install(modelfile, search_path=None):
    found = _find_ollama(search_path) is not None
    if not isinstance(modelfile, str) or modelfile == "" or not os.path.isfile(modelfile):
        return {"ollama_found": found, "create_command": "", "hint": HINT_MISSING_MODELFILE}
    name = _model_name(modelfile)
    command = "ollama create " + name + " -f " + shlex.quote(os.path.abspath(modelfile))  # 取り込みの 1 行
    if not found:
        return {"ollama_found": False, "create_command": command, "hint": HINT_NO_OLLAMA}
    return {"ollama_found": True, "create_command": command, "hint": HINT_READY}


# {"責務":{"runtime_install_op":"op: runtime_install。Ollama への取り込みの案内と確認の入口"},
#  "処理":["要求から modelfile と search_path を読む（無い時は None）","runtime_install を呼ぶ"],
#  "引数":{"req":"{op, modelfile（Modelfile のパス）}。search_path は試験用に任意で渡せる"},
#  "戻り値":"runtime_install の結果の辞書","副作用":{"ファイル":"なし"},"エラー":"なし（不正な値は hint で返す）"}
def runtime_install_op(req):
    modelfile = req.get("modelfile") if isinstance(req, dict) else None
    search_path = req.get("search_path") if isinstance(req, dict) else None
    if not isinstance(search_path, str):
        search_path = None
    return runtime_install(modelfile, search_path)
