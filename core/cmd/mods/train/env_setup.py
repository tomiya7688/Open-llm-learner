# 学習環境の導入を画面から行う（U561）。固定の場所の tools/setup_train_env.sh だけを、シェルを通さずに起動する。
# {"責務":{"module":"setup_train_env.sh の計画の表示（--dry-run）と、確認つきの実行を行い、出力を EVENT 行として逐次流す"},
#  "処理":["plan: スクリプトを --dry-run で起動し、出力を集めて返す（何も入れない）","run: confirm が true の時だけ起動し、出力の一行ずつを EVENT として標準出力へ出す","env_setup_op: serve_main が登録する op（mode は plan か run）"],
#  "引数":[],"戻り値":[],"副作用":{"プロセス":"run が bash で setup_train_env.sh を起動する（pip などを動かす）","標準出力":"run が進捗の EVENT 行を出す"},
#  "補足":["スクリプトのパスはこのファイルから決めた固定の場所だけ。要求からは受けない","引数は配列で渡し、シェルを通さない。許す引数は --force だけ","環境変数は継承するが、要求からは受けない"]}
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.realpath(os.path.join(HERE, "..", "..", "..", "..", "tools", "setup_train_env.sh"))  # 固定の場所
TIMEOUT_SECONDS = 1800  # 実行の上限（秒）
MAX_LINES = 2000  # 計画で集める出力の行数の上限


# 入力の誤り（利用者が直せる誤り）を表す。op の入口で trainer.InputError に変える。
class EnvSetupError(ValueError):
    pass


# {"責務":{"_args_of":"要求から、スクリプトへ渡す引数の配列を作る"},"引数":{"req":"要求の辞書（force は真偽値だけ）","dry":"計画なら True"},"戻り値":{"args":"[--dry-run][--force] の配列"},"エラー":{"EnvSetupError":"force が真偽値でない時"}}
def _args_of(req, dry):
    force = req.get("force", False)
    if not isinstance(force, bool):
        raise EnvSetupError("force は true か false にしてください")
    args = []
    if dry:
        args.append("--dry-run")
    if force:
        args.append("--force")
    return args


# {"責務":{"_check_script":"スクリプトが実在するファイルかを確かめる"},"引数":{"script":"スクリプトのパス"},"エラー":{"EnvSetupError":"見つからない時"}}
def _check_script(script):
    if not os.path.isfile(script):
        raise EnvSetupError("導入のスクリプト（tools/setup_train_env.sh）が見つかりません")


# {"責務":{"_spawn":"bash でスクリプトを、配列の引数で（シェルを通さず）起動する"},"引数":{"script":"パス","args":"引数の配列"},"戻り値":{"proc":"出力（標準出力と標準エラーを合わせたもの）を読める Popen"}}
def _spawn(script, args):
    return subprocess.Popen(["bash", script] + args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", bufsize=1)


# {"責務":{"plan":"導入の計画を表示する。--dry-run で起動するだけで、何も入れない"},
#  "処理":["force を検査する","--dry-run を付けて起動し、出力の行を集める（MAX_LINES まで）"],
#  "引数":{"req":"{force?}","script":"試験用の差し替え（要求からは渡らない）"},"戻り値":{"result":"{mode:plan, exit_code, lines, truncated}"},
#  "エラー":{"EnvSetupError":"引数の誤り・スクリプトが無い時"}}
def plan(req, script=SCRIPT):
    args = _args_of(req, True)
    _check_script(script)
    proc = _spawn(script, args)
    lines, truncated = [], False
    try:
        out, _ = proc.communicate(timeout=TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.communicate()
        raise EnvSetupError("計画の表示が時間内に終わりませんでした")
    for line in out.splitlines():
        if len(lines) >= MAX_LINES:
            truncated = True
            break
        lines.append(line)
    return {"mode": "plan", "exit_code": proc.returncode, "lines": lines, "truncated": truncated}


# {"責務":{"run":"確認つきで導入を実行し、出力の一行ずつを EVENT として流す"},
#  "処理":["confirm が true（真偽値）でなければ、何も起動せず拒否する","--dry-run なしで起動する","出力の一行ごとに EVENT 行（name: env_setup）を標準出力へ出す","終了コードを結果として返す"],
#  "引数":{"req":"{confirm, force?}","script":"試験用の差し替え（要求からは渡らない）"},"戻り値":{"result":"{mode:run, exit_code, ok, line_count}"},
#  "副作用":{"プロセス":"導入のスクリプトを起動する","標準出力":"EVENT 行"},"エラー":{"EnvSetupError":"確認なし・引数の誤り・スクリプトが無い時"}}
def run(req, script=SCRIPT):
    if req.get("confirm") is not True:
        raise EnvSetupError("実行には confirm: true（確認）が必要です。確認なしでは実行しません")
    args = _args_of(req, False)
    _check_script(script)
    proc = _spawn(script, args)
    count = 0
    try:
        for line in proc.stdout:
            count += 1
            print("EVENT: " + json.dumps({"name": "env_setup", "data": {"line": line.rstrip("\n"), "n": count}}, ensure_ascii=False), flush=True)
        proc.wait(timeout=TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()
        raise EnvSetupError("導入が時間内に終わりませんでした")
    finally:
        proc.stdout.close()
    return {"mode": "run", "exit_code": proc.returncode, "ok": proc.returncode == 0, "line_count": count}


# {"責務":{"env_setup_op":"op の入口。mode が plan なら計画、run なら確認つきの実行。誤りは trainer.InputError にする"},
#  "引数":{"req":"{mode, confirm?, force?}"},"戻り値":{"result":"plan か run の結果"},"エラー":{"trainer.InputError":"mode の誤り・確認なし・引数の誤り"}}
def env_setup_op(req):
    try:
        mode = req.get("mode")
        if mode == "plan":
            return plan(req)
        if mode == "run":
            return run(req)
        raise EnvSetupError("mode は plan か run にしてください")
    except EnvSetupError as exc:
        import trainer  # 重い読込みは誤りの時まで遅らせる
        raise trainer.InputError(str(exc)) from exc
