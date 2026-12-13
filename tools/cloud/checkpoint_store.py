#!/usr/bin/env python3
# 学習の途中の状態（checkpoint.pt）を、専用の Git ブランチに保存し、別のセッションから取り戻す。
# 大きいファイルは GitHub の上限（100 MB）を超えないように分割し、sha256 で検証する。
# main には触れない。ブランチは training-checkpoints で始まる名前だけを受け付ける。
# {"責務":{"module":"checkpoint.pt の分割保存（save）と取り戻し（restore）。古い版は残さない（孤立したコミットで置き換える）"},
#  "処理":["save: 分割し manifest.json を付けて、孤立したコミットを作り、期待した古い版と一致する時だけ強制 push する",
#    "restore: ブランチを取得し、各部分の sha256 と全体の sha256 を確かめてから checkpoint.pt を一時ファイル経由で書く"],
#  "補足":"全状態（モデル・オプティマイザ・乱数・step）をそのまま保存するため、再開は一度の学習と一致する。縮小（fp16 化）はしない。"}
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

# 分割の大きさ。GitHub の単一ファイル上限 100 MB より十分小さく取る
CHUNK_BYTES = 90 * 1024 * 1024
BRANCH_PREFIX = "training-checkpoints"
CKPT_NAME = "checkpoint.pt"
MANIFEST = "manifest.json"
FORMAT = "open-llm-learner.checkpoint-store"
FORMAT_VERSION = 1


class StoreError(Exception):
    # {"責務":{"StoreError":"保存・取り戻しで、利用者の入力や検証が合わない時の例外"}}
    pass


def check_branch(branch):
    # {"責務":{"check_branch":"保存先のブランチ名が専用の名前か確かめる"},
    #  "引数":{"branch":"ブランチ名"},"戻り値":"なし（不正なら StoreError）","エラー":{"StoreError":"training-checkpoints で始まらない、または main 等"}}
    if not branch.startswith(BRANCH_PREFIX) or "/" in branch or ".." in branch:
        raise StoreError(f"保存先は {BRANCH_PREFIX} で始まる専用ブランチだけです: {branch}")


def sha256_file(path):
    # {"責務":{"sha256_file":"ファイルの sha256 を、大きいファイルでも一定のメモリで求める"},
    #  "引数":{"path":"ファイル"},"戻り値":"16進の文字列"}
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def split_file(src, dst_dir, chunk_bytes=CHUNK_BYTES):
    # {"責務":{"split_file":"checkpoint.pt を chunk_bytes 以下の部分に分け、部分の情報の一覧を返す"},
    #  "引数":{"src":"元のファイル","dst_dir":"部分の置き場所","chunk_bytes":"一部分の大きさ（バイト）"},
    #  "戻り値":"[{name, sha256, bytes}] の一覧","副作用":{"ファイル":"dst_dir に checkpoint.pt.partNNN を書く"},
#  "エラー":{"ValueError":"chunk_bytes が 1 未満（0 だと部分が一つも作られず、保存が復元できなくなるため）"}}
    if chunk_bytes < 1:
        raise ValueError("部分の大きさは 1 バイト以上にしてください")
    parts = []
    with open(src, "rb") as f:
        index = 0
        while True:
            block = f.read(chunk_bytes)
            if not block:
                break
            name = f"{CKPT_NAME}.part{index:03d}"
            path = os.path.join(dst_dir, name)
            with open(path, "wb") as out:
                out.write(block)
            parts.append({"name": name, "sha256": hashlib.sha256(block).hexdigest(), "bytes": len(block)})
            index += 1
    return parts


def run_git(args, cwd, env=None, check=True):
    # {"責務":{"run_git":"git を指定のフォルダで実行し、標準出力を返す"},
    #  "引数":{"args":"git の引数の一覧","cwd":"実行するフォルダ","env":"環境変数（任意）","check":"失敗時に例外にするか"},
    #  "戻り値":"標準出力（末尾の空白を除く）","エラー":{"StoreError":"check が真で git が失敗した時"}}
    proc = subprocess.run(["git", *args], cwd=cwd, env=env, capture_output=True, text=True)
    if check and proc.returncode != 0:
        raise StoreError(f"git {' '.join(args[:2])} が失敗しました: {proc.stderr.strip()[:300]}")
    return proc.stdout.strip()


def remote_head(remote, branch, cwd):
    # {"責務":{"remote_head":"リモートの専用ブランチの現在のコミットを返す（無ければ空文字）"},
    #  "引数":{"remote":"リモートの場所","branch":"ブランチ名","cwd":"実行フォルダ"},"戻り値":"コミットの sha または空文字"}
    out = run_git(["ls-remote", "--heads", remote, f"refs/heads/{branch}"], cwd=cwd)
    return out.split()[0] if out else ""


def save(ckpt_dir, remote, branch, workdir, chunk_bytes=CHUNK_BYTES):
    # {"責務":{"save":"checkpoint.pt を分割して専用ブランチに置く。前の版は残さない（孤立したコミットで置き換える）"},
    #  "処理":["checkpoint.pt の存在を確かめる","部分に分けて manifest.json を書く","作業用の一時 Git で孤立したコミットを作る",
    #    "リモートの現在の版を期待値にして強制 push する（別の人が先に進めていたら拒否）"],
    #  "引数":{"ckpt_dir":"checkpoint.pt のあるフォルダ","remote":"push 先","branch":"専用ブランチ名","workdir":"作業用フォルダ",
    #    "chunk_bytes":"一部分の大きさ（既定は GitHub の上限より小さい値）"},
    #  "戻り値":"manifest の内容（dict）","エラー":{"StoreError":"入力・push・検証の失敗"},
    #  "副作用":{"ファイル":"workdir 以下に一時ファイルを書く","リモート":"専用ブランチを置き換える"}}
    check_branch(branch)
    src = os.path.join(ckpt_dir, CKPT_NAME)
    if not os.path.isfile(src):
        raise StoreError(f"checkpoint.pt がありません: {src}")
    os.makedirs(workdir, exist_ok=True)
    stage = os.path.join(workdir, "stage")
    gitdir = os.path.join(workdir, "store.git")
    shutil.rmtree(stage, ignore_errors=True)
    os.makedirs(stage)
    # 学習が次の版を書いても、この保存は同じ版を読むように硬いリンクで固定する（学習側は置き換えで書く）
    snapshot = os.path.join(workdir, "snapshot.pt")
    if os.path.exists(snapshot):
        os.remove(snapshot)
    try:
        os.link(src, snapshot)
    except OSError:
        shutil.copyfile(src, snapshot)
    parts = split_file(snapshot, stage, chunk_bytes)
    manifest = {"format": FORMAT, "version": FORMAT_VERSION, "file": CKPT_NAME,
                "bytes": os.path.getsize(snapshot), "sha256": sha256_file(snapshot), "parts": parts}
    with open(os.path.join(stage, MANIFEST), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    # 作業用の Git は、保存のたびに作り直す（履歴を増やさないため孤立したコミットだけにする）
    if os.path.exists(gitdir):
        shutil.rmtree(gitdir)
    run_git(["init", "--bare", "-q", gitdir], cwd=workdir)
    env = dict(os.environ, GIT_INDEX_FILE=os.path.join(workdir, "index"))
    run_git(["--git-dir", gitdir, "--work-tree", stage, "add", "-A"], cwd=workdir, env=env)
    tree = run_git(["--git-dir", gitdir, "write-tree"], cwd=workdir, env=env)
    commit = run_git(["--git-dir", gitdir, "-c", "user.name=checkpoint-store", "-c", "user.email=checkpoint-store@localhost",
                      "commit-tree", tree, "-m", f"checkpoint {manifest['sha256'][:12]}"], cwd=workdir)
    expected = remote_head(remote, branch, cwd=workdir)
    lease = f"--force-with-lease=refs/heads/{branch}:{expected}"
    run_git(["--git-dir", gitdir, "push", lease, remote, f"{commit}:refs/heads/{branch}"], cwd=workdir)
    return manifest


def restore(ckpt_dir, remote, branch, workdir):
    # {"責務":{"restore":"専用ブランチから checkpoint.pt を取り戻す。各部分と全体の sha256 を確かめてから置く"},
    #  "処理":["ブランチを取得する","manifest の形式と版を確かめる","部分を結合し、sha256 を確かめる","一時ファイル経由で checkpoint.pt を置く"],
    #  "引数":{"ckpt_dir":"書き出し先のフォルダ","remote":"取得元","branch":"専用ブランチ名","workdir":"作業用フォルダ"},
    #  "戻り値":"manifest の内容（dict）","エラー":{"StoreError":"ブランチが無い・形式違い・検証の不一致"}}
    check_branch(branch)
    os.makedirs(workdir, exist_ok=True)
    gitdir = os.path.join(workdir, "fetch.git")
    shutil.rmtree(gitdir, ignore_errors=True)
    run_git(["init", "--bare", "-q", gitdir], cwd=workdir)
    run_git(["--git-dir", gitdir, "fetch", "-q", "--depth", "1", remote, f"refs/heads/{branch}:refs/heads/{branch}"], cwd=workdir)
    stage = os.path.join(workdir, "restore")
    shutil.rmtree(stage, ignore_errors=True)
    os.makedirs(stage)
    run_git(["--git-dir", gitdir, "--work-tree", stage, "checkout", branch, "--", "."], cwd=workdir)
    with open(os.path.join(stage, MANIFEST), encoding="utf-8") as f:
        manifest = json.load(f)
    if manifest.get("format") != FORMAT or manifest.get("version") != FORMAT_VERSION:
        raise StoreError("保存の形式または版が違います")
    tmp = os.path.join(ckpt_dir, CKPT_NAME + ".tmp")
    os.makedirs(ckpt_dir, exist_ok=True)
    h = hashlib.sha256()
    with open(tmp, "wb") as out:
        for part in manifest["parts"]:
            with open(os.path.join(stage, part["name"]), "rb") as f:
                data = f.read()
            if hashlib.sha256(data).hexdigest() != part["sha256"] or len(data) != part["bytes"]:
                os.remove(tmp)
                raise StoreError(f"部分が壊れています: {part['name']}")
            h.update(data)
            out.write(data)
    if h.hexdigest() != manifest["sha256"]:
        os.remove(tmp)
        raise StoreError("結合後の sha256 が一致しません")
    os.replace(tmp, os.path.join(ckpt_dir, CKPT_NAME))
    return manifest


def main(argv=None):
    # {"責務":{"main":"コマンドラインから save / restore を呼ぶ"},"引数":{"argv":"引数（省略時は実際の引数）"},"戻り値":"終了コード"}
    p = argparse.ArgumentParser(description="学習の checkpoint を専用 Git ブランチに保存・取得する")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("save", "restore"):
        s = sub.add_parser(name)
        s.add_argument("--dir", required=True, help="checkpoint.pt のフォルダ")
        s.add_argument("--remote", required=True, help="リモートの場所（URL またはパス）")
        s.add_argument("--branch", default=f"{BRANCH_PREFIX}")
        s.add_argument("--workdir", default=None, help="作業用フォルダ（省略時は一時フォルダ）")
    args = p.parse_args(argv)
    workdir = args.workdir or tempfile.mkdtemp(prefix="ckpt-store-")
    os.makedirs(workdir, exist_ok=True)
    try:
        if args.cmd == "save":
            result = save(args.dir, args.remote, args.branch, workdir)
        else:
            result = restore(args.dir, args.remote, args.branch, workdir)
    except StoreError as e:
        print(f"エラー: {e}", file=sys.stderr)
        return 1
    print(json.dumps({"ok": True, "bytes": result["bytes"], "parts": len(result["parts"]), "sha256": result["sha256"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
