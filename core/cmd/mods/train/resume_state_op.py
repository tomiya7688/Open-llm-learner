# 学習画面の再開ボタン（G14）が使う、再開状態ファイルの検査の op。
# {"責務":{"module":"学習フォルダの再開状態ファイル（resume_state.json）を読み、resume_state_check の判定を返す"},
#  "処理":["out_dir を検査し、直下の resume_state.json を読む","JSON の dict なら check_resume_state で検査する","読めない・dict でない時は ok を偽にして理由を errors に入れる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"読むだけ。書き換えない"},
#  "補足":["検査の基準は resume_state_check.check_resume_state に一つだけ置く（画面では再実装しない）","ファイルが無い時は trainer.InputError（400）にする"]}
import json
import os

from resume_state_check import check_resume_state

# 学習フォルダの直下に置く再開状態ファイルの名前
STATE_FILE_NAME = "resume_state.json"


# {"責務":{"_out_dir_of":"要求から学習フォルダの実パスを取る。空や文字列以外は拒否する"},"引数":{"req":"要求の辞書（out_dir）"},"戻り値":{"path":"学習フォルダの実パス"},"エラー":{"ValueError":"out_dir が空でない文字列でない時"}}
def _out_dir_of(req):
    out_dir = req.get("out_dir") if isinstance(req, dict) else None
    if not isinstance(out_dir, str) or not out_dir.strip() or "\0" in out_dir:
        raise ValueError("out_dir は空でない文字列（学習の保存先のフォルダ）で指定してください")
    return os.path.realpath(out_dir.strip())


# {"責務":{"resume_state_check_op":"学習フォルダの再開状態ファイルを検査し、{ok, errors} を返す（op の入口）"},
#  "処理":["out_dir の検査、フォルダの直下の resume_state.json の有無を確かめる","JSON を読み、dict なら check_resume_state に渡す","dict でない・読めない時は ok を偽にし、理由を errors に入れる"],
#  "引数":{"req":"{out_dir: 学習フォルダのパス}"},
#  "戻り値":{"ok":"再開してよいなら真","errors":"問題の日本語の文の list（問題が無ければ空）","path":"検査した状態ファイルの実パス"},
#  "副作用":"なし（読むだけ）",
#  "エラー":{"InputError":"out_dir の誤り、フォルダ・状態ファイルが無い時（400）"}}
def resume_state_check_op(req):
    import trainer  # 重い読込みは誤りの時まで遅らせる

    try:
        folder = _out_dir_of(req)
    except ValueError as exc:
        raise trainer.InputError(str(exc)) from exc
    path = os.path.join(folder, STATE_FILE_NAME)
    if not os.path.isfile(path):
        raise trainer.InputError("再開の状態ファイル（resume_state.json）が見つかりません")

    # 読めない・JSON でない・dict でない時は再開させず、理由を返す。
    try:
        with open(path, encoding="utf-8") as fh:
            state = json.load(fh)
    except (OSError, ValueError) as exc:
        return {"ok": False, "errors": ["状態ファイルを読めません: " + str(exc)], "path": path}
    if not isinstance(state, dict):
        return {"ok": False, "errors": ["状態ファイルの中身が JSON のオブジェクトではありません"], "path": path}

    result = check_resume_state(state)
    return {"ok": result["ok"], "errors": result["errors"], "path": path}
