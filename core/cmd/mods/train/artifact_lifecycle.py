"""成果物の段階の操作（昇格・巻き戻し・整理の計画と実行）を行う純粋な層です。

設計書 docs/design/model-artifact-lifecycle.md の 8（Promotion）・9（Rollback）・10（Garbage Collection）に従います。
ファイル操作は、引数で渡されたフォルダの中だけに限ります。外へ出るパス（リンクで抜ける場合を含む）は ValueError にします。
"""

import os
import shutil
import tempfile


# {"責務":"パスの実パスを求める（リンクを解決する）","処理":["os.path.realpath でリンクを解決した絶対パスを返す"],"引数":{"path":"調べるパス（str）"},"戻り値":{"型":"str","内容":"実パス"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"なし","補足":"存在しないパスでもそのまま解決して返す"}
def _real(path):
    # リンクを解決した実パスにそろえる
    return os.path.realpath(path)


# {"責務":"子のパスが根のフォルダの中（根そのものを含む）にあるかを判定する","処理":["両方を実パスにそろえる","子が根と同じか、根の下にあるかを返す"],"引数":{"child":"調べるパス（str）","root":"根のフォルダ（str）"},"戻り値":{"型":"bool","内容":"根の中なら真"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":"なし","補足":"文字列の前方一致ではなく、区切り文字つきで比べる"}
def _is_inside(child, root):
    # 区切り文字を付けて比べ、/a/bc が /a/b の中と誤判定されないようにする
    child_real = _real(child)
    root_real = _real(root)
    return child_real == root_real or child_real.startswith(root_real + os.sep)


# {"責務":"パスが根のフォルダの中にあることを確かめ、外なら拒否する","処理":["_is_inside で判定する","外なら日本語の ValueError を投げる"],"引数":{"path":"調べるパス（str）","root":"根のフォルダ（str）","label":"エラーに出す名前（str）"},"戻り値":{"型":"なし","内容":"中なら何も返さない"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"パスが根の外にある時"}}
def _ensure_inside(path, root, label):
    # 外のパスは一切扱わない
    if not _is_inside(path, root):
        raise ValueError(f"{label}が指定のフォルダの外にあるため拒否します: {path}")


# {"責務":"フォルダの下の通常ファイルの相対パスを一覧にする（リンクは拒否する）","処理":["os.walk でリンクへは下りずに走査する","リンクのファイルやフォルダが見つかれば ValueError にする","通常ファイルの相対パスを名前順に返す"],"引数":{"root":"走査するフォルダ（str）"},"戻り値":{"型":"list","内容":"フォルダからの相対パス（str）の名前順の一覧"},"副作用":{"ファイル":"読むだけ","通信":"なし"},"エラー":{"ValueError":"リンクが含まれる時"}}
def _list_files(root):
    rels = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        # リンクのフォルダは扱わない（走査にも入れない）
        for name in dirnames:
            full = os.path.join(dirpath, name)
            if os.path.islink(full):
                raise ValueError(f"リンクは扱いません: {full}")
        for name in filenames:
            full = os.path.join(dirpath, name)
            if os.path.islink(full):
                raise ValueError(f"リンクは扱いません: {full}")
            rels.append(os.path.relpath(full, root))
    return sorted(rels)


# {"責務":"フォルダが実在することを確かめ、実パスを返す","処理":["文字列でなければ ValueError にする","実パスがフォルダでなければ ValueError にする"],"引数":{"path":"フォルダのパス（str）","label":"エラーに出す名前（str）"},"戻り値":{"型":"str","内容":"フォルダの実パス"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{"ValueError":"文字列でない、またはフォルダでない時"}}
def _require_dir(path, label):
    if not isinstance(path, str) or path.strip() == "":
        raise ValueError(f"{label}は空でない文字列で指定してください")
    real = _real(path)
    if not os.path.isdir(real):
        raise ValueError(f"{label}がフォルダとして見つかりません: {path}")
    return real


# {"責務":"ファイルを一時ファイル経由で置き換える（途中で壊れた中身を残さない）","処理":["宛先と同じフォルダに一時ファイルを作る","元ファイルの中身を一時ファイルへコピーする","os.replace で宛先へ一度に置き換える","失敗したら一時ファイルを消して例外を投げ直す"],"引数":{"src":"コピー元のファイル（str）","dst":"宛先のファイル（str）。宛先のフォルダは作成済みであること"},"戻り値":{"型":"なし","内容":"宛先が差し替わる"},"副作用":{"ファイル":"宛先のファイルを置き換える。失敗時は一時ファイルを消す","通信":"なし"},"エラー":{"OSError":"コピーや置き換えに失敗した時（一時ファイルは消す）"},"補足":"同じフォルダ内の os.replace なので、読む側は旧い中身か新しい中身のどちらかだけを見る"}
def _copy_atomic(src, dst):
    parent = os.path.dirname(dst)
    fd, tmp = tempfile.mkstemp(dir=parent, prefix=".tmp-")
    os.close(fd)
    try:
        shutil.copyfile(src, tmp)
        os.replace(tmp, dst)
    except BaseException:
        # 失敗時は一時ファイルを残さない
        if os.path.lexists(tmp):
            os.remove(tmp)
        raise


# {"責務":"候補の成果物を正本のフォルダへ昇格（Promotion）する","処理":["候補と正本が実在のフォルダで、互いに重ならないことを確かめる","候補の下の通常ファイルを一覧にし、リンクがあれば拒否する","正本の中に書く先がすべて正本の中にあることを確かめる（書く前に全部検査する）","backup_dir が指定されていれば、置き換える前の正本のファイルを backup_dir へ原子的にコピーする","候補の各ファイルを正本へ一時ファイル経由で原子的にコピーする"],"引数":{"candidate_dir":"候補の成果物のフォルダ（str）。読むだけ","canonical_dir":"正本のフォルダ（str）。無ければ作る","backup_dir":"置き換え前の正本を退避するフォルダ（str または None）。None なら退避しない"},"戻り値":{"型":"dict","内容":{"promoted":"正本へ書いた相対パスの一覧","backed_up":"退避した相対パスの一覧（退避しない時は空）"}},"副作用":{"ファイル":"正本のフォルダ内のファイルを置き換える。backup_dir 指定時はその中へ退避を書く","通信":"なし"},"エラー":{"ValueError":"パスの誤り・外へのパス・リンク・候補と正本の重なり・書く先が外にある時。検査は書き込みの前に行う"},"補足":"正本にだけ在って候補に無いファイルは消さない（削除は gc の役目）"}
def promote(candidate_dir, canonical_dir, backup_dir=None):
    cand = _require_dir(candidate_dir, "candidate_dir")
    # 正本は無ければ作る（作るのは検査の後）
    canon = _real(canonical_dir) if isinstance(canonical_dir, str) and canonical_dir.strip() else None
    if canon is None:
        raise ValueError("canonical_dir は空でない文字列で指定してください")
    if _is_inside(cand, canon) or _is_inside(canon, cand):
        raise ValueError("候補と正本が重なっているため昇格を拒否します")

    rels = _list_files(cand)
    if not rels:
        raise ValueError("候補のフォルダに昇格するファイルがありません")

    backup = None
    if backup_dir is not None:
        if not isinstance(backup_dir, str) or backup_dir.strip() == "":
            raise ValueError("backup_dir は空でない文字列で指定してください")
        backup = _real(backup_dir)
        if _is_inside(backup, canon) or _is_inside(canon, backup) or _is_inside(backup, cand) or _is_inside(cand, backup):
            raise ValueError("退避先が候補または正本と重なっているため拒否します")

    # 書く先をすべて検査してから書き始める（途中で外へ出ないように）
    targets = []
    for rel in rels:
        dst = os.path.join(canon, rel)
        _ensure_inside(os.path.dirname(dst), canon, "書き込み先のフォルダ")
        if os.path.islink(dst):
            raise ValueError(f"正本にリンクがあるため拒否します: {rel}")
        targets.append((os.path.join(cand, rel), dst, rel))

    os.makedirs(canon, exist_ok=True)
    backed_up = []
    for _src, dst, rel in targets:
        # 置き換える前の正本を退避する（指定がある時だけ）
        if backup is not None and os.path.isfile(dst):
            saved = os.path.join(backup, rel)
            os.makedirs(os.path.dirname(saved), exist_ok=True)
            _ensure_inside(saved, backup, "退避先のファイル")
            _copy_atomic(dst, saved)
            backed_up.append(rel)

    promoted = []
    for src, dst, rel in targets:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        _copy_atomic(src, dst)
        promoted.append(rel)
    return {"promoted": promoted, "backed_up": backed_up}


# {"責務":"退避先の成果物で正本を元に戻す（Rollback）","処理":["正本と退避先が実在のフォルダで、互いに重ならないことを確かめる","退避先の通常ファイルを一覧にし、リンクがあれば拒否する","書く先がすべて正本の中にあることを確かめ、無ければ ValueError にする","退避先の各ファイルを正本へ一時ファイル経由で原子的にコピーする"],"引数":{"canonical_dir":"戻す先の正本のフォルダ（str）","backup_dir":"戻す元の退避先のフォルダ（str）。読むだけで消さない"},"戻り値":{"型":"dict","内容":{"restored":"正本へ戻した相対パスの一覧"}},"副作用":{"ファイル":"正本のフォルダ内のファイルを置き換える。退避先は変えない（履歴を残す）","通信":"なし"},"エラー":{"ValueError":"パスの誤り・退避先が空・外へのパス・リンク・重なりがある時。書き込みの前に検査する"},"補足":"退避先に無いファイルは消さない。Training/Export の履歴には触れない"}
def rollback(canonical_dir, backup_dir):
    canon = _require_dir(canonical_dir, "canonical_dir")
    back = _require_dir(backup_dir, "backup_dir")
    if _is_inside(back, canon) or _is_inside(canon, back):
        raise ValueError("退避先と正本が重なっているため巻き戻しを拒否します")

    rels = _list_files(back)
    if not rels:
        raise ValueError("退避先に巻き戻すファイルがありません")

    # 書く先を先に全部検査する
    targets = []
    for rel in rels:
        dst = os.path.join(canon, rel)
        _ensure_inside(os.path.dirname(dst), canon, "書き込み先のフォルダ")
        if os.path.islink(dst):
            raise ValueError(f"正本にリンクがあるため拒否します: {rel}")
        targets.append((os.path.join(back, rel), dst, rel))

    restored = []
    for src, dst, rel in targets:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        _copy_atomic(src, dst)
        restored.append(rel)
    return {"restored": restored}


# {"責務":"成果物フォルダを整理するための削除の計画を作る（削除はしない）","処理":["artifact_dirs と keep_count と protected を検査する","各フォルダを実パスにそろえ、重複を除く","protected に含まれるフォルダは必ず残す","残りを更新時刻の新しい順に並べ、新しい keep_count 件を残す","残りを削除の候補（delete）として返す"],"引数":{"artifact_dirs":"成果物フォルダの一覧（str の list）。読むだけ","keep_count":"残す件数（0 以上の int）","protected":"必ず残すパスの一覧（正本・指定された成果物・必要なチェックポイント。str の list。省略可）"},"戻り値":{"型":"dict","内容":{"keep":"残す実パスの一覧","delete":"削除候補の実パスの一覧","protected":"保護で残した実パスの一覧"}},"副作用":{"ファイル":"なし（読むだけ）","通信":"なし"},"エラー":{"ValueError":"引数の型や値の誤り、またはフォルダでないものがある時"},"補足":"削除はしない。実際の削除は gc_apply が計画どおりに行う"}
def gc_plan(artifact_dirs, keep_count, protected=()):
    if not isinstance(artifact_dirs, (list, tuple)):
        raise ValueError("artifact_dirs は文字列の一覧で指定してください")
    if isinstance(keep_count, bool) or not isinstance(keep_count, int) or keep_count < 0:
        raise ValueError("keep_count は 0 以上の整数で指定してください")
    if not isinstance(protected, (list, tuple)):
        raise ValueError("protected は文字列の一覧で指定してください")

    # 保護するパスを実パスにそろえる
    protected_set = {_require_dir(p, "protected の項目") for p in protected}

    dirs = []
    seen = set()
    for path in artifact_dirs:
        real = _require_dir(path, "artifact_dirs の項目")
        if real not in seen:
            seen.add(real)
            dirs.append(real)

    kept_protected = sorted(d for d in dirs if d in protected_set)
    rest = [d for d in dirs if d not in protected_set]
    # 更新時刻の新しい順（同じ時刻は名前順）に並べ、新しいものから残す
    rest.sort(key=lambda d: (-os.stat(d).st_mtime, d))
    kept_recent = sorted(rest[:keep_count])
    delete = sorted(rest[keep_count:])
    keep = sorted(set(kept_protected) | set(kept_recent))
    return {"keep": keep, "delete": delete, "protected": kept_protected}


# {"責務":"gc_plan が作った計画のうち、削除候補だけを根の中で消す（Garbage Collection の実行）","処理":["plan が dict で delete が str の一覧であることを確かめる","根が実在のフォルダであることを確かめる","削除候補のすべてが根の中（根そのものを除く）で、リンクでなく、keep に無いことを確かめる","全部の検査が通ってから順に shutil.rmtree で消す"],"引数":{"plan":"gc_plan の戻り値（dict）","root":"削除を許す根のフォルダ（str）"},"戻り値":{"型":"dict","内容":{"deleted":"消した実パスの一覧"}},"副作用":{"ファイル":"計画の削除候補のフォルダを消す","通信":"なし"},"エラー":{"ValueError":"計画の形が不正、根の外・根そのもの・リンク・keep に含まれるパスがある時。検査は削除の前に全件行う"},"補足":"計画に無いパスは消さない。根の外は一切消さない"}
def gc_apply(plan, root):
    if not isinstance(plan, dict) or not isinstance(plan.get("delete"), (list, tuple)):
        raise ValueError("plan は delete を持つ dict（gc_plan の戻り値）で指定してください")
    root_real = _require_dir(root, "root")
    keep = set(plan.get("keep", []) or [])

    # 全件を先に検査する（一件でも危ないものがあれば何も消さない）
    targets = []
    for path in plan["delete"]:
        if not isinstance(path, str) or path.strip() == "":
            raise ValueError("delete の項目は空でない文字列で指定してください")
        if os.path.islink(path):
            raise ValueError(f"リンクは削除しません: {path}")
        real = _real(path)
        if real == root_real or not _is_inside(real, root_real):
            raise ValueError(f"根の外（または根そのもの）は削除しません: {path}")
        if real in keep:
            raise ValueError(f"残す指定のパスは削除しません: {path}")
        if not os.path.isdir(real):
            raise ValueError(f"削除候補がフォルダではありません: {path}")
        targets.append(real)

    deleted = []
    for real in targets:
        shutil.rmtree(real)
        deleted.append(real)
    return {"deleted": deleted}
