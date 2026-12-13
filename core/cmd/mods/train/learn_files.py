# 学習画面の成果物フォルダの探索と削除（U553）。フォルダの外へ出る指定は拒否し、確認のない削除はしない純粋な処理。
# {"責務":{"module":"成果物の置き場（root）の直下のフォルダを一覧し、確認つきで一つ削除する"},
#  "処理":["list_artifacts: root 直下のフォルダの名前・種類・大きさを返す","delete_artifact: 名前を検査し、確認があり、root の直下の実フォルダだけを消す","artifact_list_op・artifact_delete_op: serve_main が登録する op の入口（入力の誤りは trainer.InputError にする）"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"delete_artifact が root 直下のフォルダ一つを再帰的に消す"},
#  "補足":["trainer は読み込まず、誤りは LearnFilesError で表す（op の入口だけが InputError へ変える）","シンボリックリンク・root 自体・入れ子の名前（a/b）・.. ・絶対パスは拒否する"]}
import os
import shutil

MAX_ENTRIES = 500  # 一覧に載せる件数の上限


# 入力の誤り（利用者が直せる誤り）を表す。op の入口で trainer.InputError に変える。
class LearnFilesError(ValueError):
    pass


# {"責務":{"_root_of":"置き場の指定を検査し、実在するフォルダの実パスを返す"},"引数":{"req":"要求の辞書（root）"},"戻り値":{"path":"root の実パス"},"エラー":{"LearnFilesError":"root が空・文字列でない・フォルダでない時"}}
def _root_of(req):
    root = req.get("root") if isinstance(req, dict) else None
    if not isinstance(root, str) or not root.strip() or "\0" in root:
        raise LearnFilesError("root は空でない文字列（成果物の置き場のフォルダ）で指定してください")
    real = os.path.realpath(root.strip())
    if not os.path.isdir(real):
        raise LearnFilesError("root がフォルダとして見つかりません")
    return real


# {"責務":{"dir_size":"フォルダ以下のファイルの大きさの合計（バイト）を返す"},"処理":["リンク先へは下りない","読めないファイルは数えない"],"引数":{"path":"フォルダ"},"戻り値":{"size":"合計バイト"}}
def dir_size(path):
    total = 0
    for base, _dirs, files in os.walk(path):
        for name in files:
            try:
                total += os.path.getsize(os.path.join(base, name))
            except OSError:
                pass  # 消えた・読めないファイルは数えない
    return total


# {"責務":{"_kind_of":"フォルダの中身から種類を決める"},"引数":{"path":"フォルダ"},"戻り値":{"kind":"package（package.json あり）・model（model.pt あり）・checkpoint（checkpoint.pt だけ）・folder"}}
def _kind_of(path):
    has = lambda n: os.path.isfile(os.path.join(path, n))
    if has("package.json"):
        return "package"
    if has("model.pt"):
        return "model"
    if has("checkpoint.pt"):
        return "checkpoint"
    return "folder"


# {"責務":{"list_artifacts":"root 直下のフォルダを、名前順に一覧にする"},
#  "処理":["root を検査する","直下のフォルダ（リンクは除く）の名前・種類・大きさ・チェックポイントの有無を集める","MAX_ENTRIES 件までにし、超えた時は truncated を真にする"],
#  "引数":{"req":"{root}"},"戻り値":{"result":"{root, entries:[{name, kind, size_bytes, has_checkpoint}], truncated}"},"エラー":{"LearnFilesError":"root の誤り"}}
def list_artifacts(req):
    root = _root_of(req)
    entries = []
    names = sorted(os.listdir(root))
    for name in names:
        path = os.path.join(root, name)
        if os.path.islink(path) or not os.path.isdir(path):
            continue
        entries.append({"name": name, "kind": _kind_of(path), "size_bytes": dir_size(path),
                        "has_checkpoint": os.path.isfile(os.path.join(path, "checkpoint.pt"))})
        if len(entries) >= MAX_ENTRIES:
            break
    return {"root": root, "entries": entries, "truncated": len(entries) >= MAX_ENTRIES and len(names) > MAX_ENTRIES}


# {"責務":{"check_name":"削除する名前が root 直下の一つのフォルダ名だけかを検査する"},
#  "引数":{"name":"名前"},"戻り値":{"name":"前後の空白を除いた名前"},"エラー":{"LearnFilesError":"空・.・..・区切り文字・絶対パス・NUL を含む時"}}
def check_name(name):
    if not isinstance(name, str) or not name.strip():
        raise LearnFilesError("name は空でない文字列で指定してください")
    name = name.strip()
    if "\0" in name or "/" in name or "\\" in name or os.path.isabs(name) or name in (".", "..") or ":" in name:
        raise LearnFilesError("name は root 直下のフォルダ名だけにしてください（.. ・絶対パス・区切り文字は使えません）")
    return name


# {"責務":{"delete_artifact":"root 直下のフォルダを一つ、確認つきで消す"},
#  "処理":["confirm が真でなければ何も消さず拒否する","root と name を検査する","対象の実パスの親が root と一致する実フォルダ（リンクでない）だけを消す"],
#  "引数":{"req":"{root, name, confirm}。confirm は true（真偽値）のときだけ有効"},"戻り値":{"result":"{deleted, freed_bytes}"},
#  "副作用":{"ファイル":"対象のフォルダを再帰的に消す"},"エラー":{"LearnFilesError":"確認なし・名前の誤り・見つからない・外を指す時"}}
def delete_artifact(req):
    if not isinstance(req, dict) or req.get("confirm") is not True:
        raise LearnFilesError("削除には confirm: true（確認）が必要です。確認なしでは消しません")
    root = _root_of(req)
    name = check_name(req.get("name"))
    target = os.path.join(root, name)
    if os.path.islink(target):
        raise LearnFilesError("リンクは削除しません（フォルダの外を指す恐れがあります）")
    if not os.path.isdir(target):
        raise LearnFilesError("対象のフォルダが見つかりません")
    if os.path.dirname(os.path.realpath(target)) != root:
        raise LearnFilesError("root の外は削除しません")
    freed = dir_size(target)
    shutil.rmtree(target)
    return {"deleted": name, "freed_bytes": freed}


# {"責務":{"artifact_folder":"root 直下の成果物フォルダ（name）の実パスを、リンクと外への出口を拒否して返す（U1204）"},
#  "処理":["root を検査し、name を root 直下の一つのフォルダ名として検査する","root/name がリンクでない実フォルダであることを確かめる","実パスの親が root と一致することを確かめる"],
#  "引数":{"req":"{root, name}"},"戻り値":{"root":"root の実パス","folder":"成果物フォルダの実パス"},
#  "エラー":{"LearnFilesError":"root・name の誤り、無い・リンク・外を指す時"}}
def artifact_folder(req):
    root = _root_of(req)
    name = check_name(req.get("name"))
    target = os.path.join(root, name)
    if os.path.islink(target) or not os.path.isdir(target):
        raise LearnFilesError("成果物フォルダが見つかりません（リンクは扱いません）")
    folder = os.path.realpath(target)
    if os.path.dirname(folder) != root:
        raise LearnFilesError("root の外は扱いません")
    return root, folder


# {"責務":{"_wrap":"純粋な関数を op の入口にする。LearnFilesError は trainer.InputError（400）にする"},"引数":{"fn":"req を受ける関数"},"戻り値":{"op":"op の関数"}}
def _wrap(fn):
    def op(req):
        try:
            return fn(req)
        except LearnFilesError as exc:
            import trainer  # 重い読込みは誤りの時まで遅らせる
            raise trainer.InputError(str(exc)) from exc
    return op


artifact_list_op = _wrap(list_artifacts)
artifact_delete_op = _wrap(delete_artifact)
