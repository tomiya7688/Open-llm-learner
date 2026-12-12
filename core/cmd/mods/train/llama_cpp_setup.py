# llama.cpp の導入を画面・CLI から行う（U621）。env_setup（U561）と同じ二段構えで、固定の argv だけをシェルを通さず起動する。
# {"責務":{"module":"llama.cpp を固定の版で取得して build し、llama-cli・llama-tokenize・llama-perplexity を作る。plan は何も起動せず、run は confirm が true の時だけ起動する"},
#  "処理":["plan: 実行する argv の一覧と固定の版（sha）を返す（副作用なし）","run: confirm が true の時だけ argv を順に起動し、進捗を EVENT 行で出す","llama_cpp_setup_op: trainer.OPS の入口"],
#  "引数":[],"戻り値":[],"副作用":{"プロセス":"run が git と cmake を起動する","ファイル":"run が INSTALL_DIR の下へ取得と build をする","標準出力":"run が EVENT 行を出す"},
#  "補足":["版は PINNED_REVISION（導入済みで build に成功した sha）に固定する","取得先は固定の URL だけ。要求からパス・URL・版は受けない","インストール先はプロジェクトのキャッシュ（~/.cache/open-llm-learner/llama.cpp）の固定の場所で、成果物フォルダではない"]}
import json
import os
import subprocess

REPO_URL = "https://github.com/ggml-org/llama.cpp.git"  # 固定の取得先
PINNED_REVISION = "87fc32a540247fdf74e0f34ed534b6790ed2501b"  # 固定の版（build に成功した取得済みの sha）
INSTALL_DIR = os.path.join(os.path.expanduser("~"), ".cache", "open-llm-learner", "llama.cpp")  # 固定のインストール先（成果物フォルダの外）
TARGETS = ("llama-cli", "llama-tokenize", "llama-perplexity")  # 作る実行ファイル
TIMEOUT_SECONDS = 3600  # 1 コマンドの上限（秒）


# 入力の誤り（利用者が直せる誤り）を表す。op の入口で trainer.InputError に変える。
class LlamaCppSetupError(ValueError):
    pass


# {"責務":{"commands":"実行する固定の argv の一覧を作る（シェル文字列は使わない）"},
#  "処理":["depth 1 でツリー無しの clone","固定の sha だけを depth 1 で fetch","FETCH_HEAD を checkout","cmake の構成","3 つのターゲットの build"],
#  "引数":{"install_dir":"インストール先（既定は固定の INSTALL_DIR。試験でだけ差し替える）"},"戻り値":{"cmds":"argv（文字列の配列）の配列"}}
def commands(install_dir=INSTALL_DIR):
    git = ["git", "-C", install_dir]
    return [
        ["git", "clone", "--depth", "1", "--no-checkout", REPO_URL, install_dir],
        git + ["fetch", "--depth", "1", "origin", PINNED_REVISION],
        git + ["checkout", "--detach", "FETCH_HEAD"],
        ["cmake", "-S", install_dir, "-B", os.path.join(install_dir, "build"), "-DCMAKE_BUILD_TYPE=Release", "-DLLAMA_CURL=OFF"],
        ["cmake", "--build", os.path.join(install_dir, "build"), "--target"] + list(TARGETS),
    ]


# {"責務":{"_check_req":"要求が空でない辞書で、許さないキーを含まないことを確かめる"},"引数":{"req":"要求"},
#  "エラー":{"LlamaCppSetupError":"辞書でない・空・許さないキーがある時"}}
def _check_req(req):
    if not isinstance(req, dict) or not req:
        raise LlamaCppSetupError("要求は空でない JSON のオブジェクトで渡してください")
    extra = set(req) - {"op", "mode", "confirm"}
    if extra:
        raise LlamaCppSetupError("指定できない項目があります: " + ", ".join(sorted(extra)))


# {"責務":{"plan":"実行する argv と固定の版を返す。何も起動しない"},"引数":{"req":"{mode:plan}"},
#  "戻り値":{"result":"{mode:plan, revision, repo_url, install_dir, commands}"}}
def plan(req):
    _check_req(req)
    return {"mode": "plan", "revision": PINNED_REVISION, "repo_url": REPO_URL, "install_dir": INSTALL_DIR, "commands": commands()}


# {"責務":{"run":"確認つきで argv を順に起動し、進捗を EVENT 行で出す"},
#  "処理":["confirm が true（真偽値）でなければ起動せず拒否する","argv を順に起動し、非 0 で止める","開始・終了ごとに EVENT 行（name: llama_cpp_setup）を出す"],
#  "引数":{"req":"{mode:run, confirm}","install_dir":"試験用の差し替え（要求からは渡らない）"},"戻り値":{"result":"{mode:run, ok, exit_code, steps}"},
#  "副作用":{"プロセス":"git・cmake を起動する","標準出力":"EVENT 行"},"エラー":{"LlamaCppSetupError":"確認なし・要求の誤り・時間切れ"}}
def run(req, install_dir=INSTALL_DIR):
    _check_req(req)
    if req.get("confirm") is not True:
        raise LlamaCppSetupError("実行には confirm: true（確認）が必要です。確認なしでは実行しません")
    cmds = commands(install_dir)
    done = 0
    code = 0
    for i, argv in enumerate(cmds, 1):
        print("EVENT: " + json.dumps({"name": "llama_cpp_setup", "data": {"step": i, "total": len(cmds), "argv": argv, "state": "start"}}, ensure_ascii=False), flush=True)
        try:
            proc = subprocess.run(argv, stdin=subprocess.DEVNULL, timeout=TIMEOUT_SECONDS, check=False)
        except subprocess.TimeoutExpired:
            raise LlamaCppSetupError("導入が時間内に終わりませんでした")
        code = proc.returncode
        print("EVENT: " + json.dumps({"name": "llama_cpp_setup", "data": {"step": i, "total": len(cmds), "state": "end", "exit_code": code}}, ensure_ascii=False), flush=True)
        if code != 0:
            break
        done += 1
    return {"mode": "run", "ok": code == 0, "exit_code": code, "steps": done}


# {"責務":{"llama_cpp_setup_op":"op の入口。mode が plan なら計画、run なら確認つきの実行。誤りは trainer.InputError にする"},
#  "引数":{"req":"{mode, confirm?}"},"戻り値":{"result":"plan か run の結果"},"エラー":{"trainer.InputError":"mode の誤り・確認なし・要求の誤り"}}
def llama_cpp_setup_op(req):
    try:
        _check_req(req)
        mode = req.get("mode")
        if mode == "plan":
            return plan(req)
        if mode == "run":
            return run(req)
        raise LlamaCppSetupError("mode は plan か run にしてください")
    except LlamaCppSetupError as exc:
        import trainer  # 重い読込みは誤りの時まで遅らせる
        raise trainer.InputError(str(exc)) from exc
