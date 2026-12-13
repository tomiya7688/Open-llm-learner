# 成果物フォルダの中のファイル一つの削除（U1204・O5）。確認を一度挟み、成果物フォルダの外は消さず、監査記録に残す。
# {"責務":{"module":"root 直下の成果物フォルダの中の通常ファイル一つを、確認つきで消し、監査記録へ追記する"},
#  "処理":["delete_artifact_file: confirm が真か・監査記録の指定があるかを確かめ、成果物フォルダと相対パスを検査する","消す前に監査記録を開けるかを確かめ、消した後に 成功 を 1 行追記する","artifact_delete_file_op: serve_main が登録する op の入口"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"成果物フォルダの中の通常ファイル一つを消し、監査記録に 1 行追記する"},
#  "補足":["成果物フォルダ全体の削除は learn_files.delete_artifact（既存）。この op はファイル単位だけを扱う","絶対パス・.. ・区切りの混じった名前・リンクは拒否する"]}
import os

import audit_log
import learn_files

OP_NAME = "/ops/artifact_delete_file"  # 監査記録に書く操作名（経路名だけ。パスは書かない）


# 削除の誤り（利用者が直せる誤り）を表す。learn_files の誤りを継承し、op の入口で InputError（400）にする。
class ArtifactDeleteError(learn_files.LearnFilesError):
    pass


# {"責務":{"_safe_relpath":"成果物フォルダの中の相対パスを検査し、正規化して返す"},
#  "処理":["文字列で、空でなく、NUL・バックスラッシュを含まないことを確かめる","絶対パスを拒否する","区切りで分け、空・. ・.. の区間が一つでもあれば拒否する"],
#  "引数":{"rel":"成果物フォルダの中の相対パス（/ 区切り）"},"戻り値":{"rel":"正規化した相対パス"},
#  "エラー":{"ArtifactDeleteError":"形が不正・絶対パス・.. を含む時"}}
def _safe_relpath(rel):
    if not isinstance(rel, str) or not rel.strip() or "\0" in rel or "\\" in rel or os.path.isabs(rel.strip()):
        raise ArtifactDeleteError("path は成果物フォルダの中の相対パス（/ 区切り）で指定してください")
    parts = rel.strip().split("/")
    if any(p in ("", ".", "..") for p in parts):
        raise ArtifactDeleteError("path に .. や空の区間は使えません（フォルダの外を指す恐れがあります）")
    return "/".join(parts)


# {"責務":{"delete_artifact_file":"成果物フォルダの中の通常ファイル一つを、確認つきで消し、監査記録へ追記する"},
#  "処理":["confirm が真（true）でなければ何も消さず拒否する","監査記録の指定（環境変数）が無ければ、記録できないので消さず拒否する","成果物フォルダを learn_files.artifact_folder で検査し、path を _safe_relpath で検査する","対象が成果物フォルダの中の、リンクでない通常ファイルであることを確かめる","監査記録を開けるかを確かめてから消し、成功 を 1 行追記する"],
#  "引数":{"req":"{root, name, path, confirm}。confirm は true（真偽値）のときだけ有効","environ":"環境変数の辞書（省略時は os.environ）"},
#  "戻り値":{"result":"{name, path, freed_bytes}"},
#  "副作用":{"ファイル":"対象の通常ファイル一つを消し、監査記録に 1 行追記する"},
#  "エラー":{"ArtifactDeleteError":"確認なし・監査記録が無い・パスや対象の誤り・監査記録に書けない"}}
def delete_artifact_file(req, environ=None):
    if not isinstance(req, dict) or req.get("confirm") is not True:
        raise ArtifactDeleteError("削除には confirm: true（確認）が必要です。確認なしでは消しません")
    env = os.environ if environ is None else environ
    audit_path = env.get(audit_log.TRAIN_AUDIT_ENV)
    if not audit_path:
        raise ArtifactDeleteError("監査記録が設定されていないため削除しません")
    user = env.get(audit_log.USER_ENV, "-")
    if not isinstance(user, str) or not audit_log._NAME_RE.match(user):
        user = "-"
    _root, folder = learn_files.artifact_folder(req)
    rel = _safe_relpath(req.get("path"))
    target = os.path.join(folder, rel)
    if os.path.islink(target) or not os.path.isfile(target):
        raise ArtifactDeleteError("対象の通常ファイルが見つかりません（リンクは消しません）")
    real = os.path.realpath(target)
    if not real.startswith(folder + os.sep):
        raise ArtifactDeleteError("成果物フォルダの外は消しません")
    try:
        log = audit_log.AuditLog(audit_path)
    except audit_log.AuditError as exc:
        raise ArtifactDeleteError(str(exc)) from exc
    freed = os.path.getsize(target)
    os.remove(target)
    try:
        log.append(user, OP_NAME, "成功")
    except audit_log.AuditError as exc:
        raise ArtifactDeleteError(f"削除は済みましたが監査記録に書けませんでした: {exc}") from exc
    return {"name": req["name"].strip(), "path": rel, "freed_bytes": freed}


# op の入口。誤りは InputError（400）にする（learn_files と同じ）。
artifact_delete_file_op = learn_files._wrap(delete_artifact_file)
