#!/usr/bin/env python3
# 実装の委任を検査する。origin/main より後のコミットを、変更したファイルの種類ごとに、必要な記録があるかを確かめる。
# {"責務":{"main":"コード・設計の変更に Implemented-By、作業表の変更に Backlog-Update の記録が無い、または model が haiku・sonnet・opus 以外なら失敗させる"},
#  "処理":["origin/main..HEAD の各コミットを列挙する","変更ファイルで分類する（コード・設計／作業表）","コード・設計は Implemented-By の model を確かめる","作業表は Backlog-Update の作業IDを確かめる","ルール文書だけのコミットは記録不要として対象外にする"],
#  "引数":[],"戻り値":["exit 0 全て OK","exit 1 NG が一つでもある"],
#  "副作用":{"標準出力":"検査の結果を一行ずつ出す"}}
import re
import subprocess
import sys

ALLOWED = {"haiku", "sonnet", "opus"}
CODE_PREFIXES = ("core/", "tools/", "docs/")
BACKLOG_FILES = {".claude/cloud-rules/UNIT_BACKLOG.tsv", ".claude/cloud-rules/UNIT_BACKLOG_DONE.tsv"}
TRAILER = re.compile(r"^Implemented-By: subagent model=(\w+)\s*$", re.MULTILINE)
BACKLOG_TRAILER = re.compile(r"^Backlog-Update:(.*)$", re.MULTILINE)
ID_PATTERN = re.compile(r"^[A-Za-z0-9]+$")


def git(*args):
    # git の出力を文字列で返す。失敗したら例外にする。
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


# {"責務":{"classify":"変更ファイルの一覧から、コード・設計と作業表が含まれるかを判定する"},"処理":["core/・tools/・docs/ で始まるファイルがあるかを見る","作業表のファイルがあるかを見る"],"引数":{"files":"変更したファイルのパス一覧"},"戻り値":{"has_code":"コード・設計の変更を含むか","has_backlog":"作業表の変更を含むか"},"副作用":"なし"}
def classify(files):
    # 変更ファイルを二つの種類に分ける。どちらも無い（ルール文書だけ等）なら対象外になる。
    has_code = any(f.startswith(CODE_PREFIXES) for f in files)
    has_backlog = any(f in BACKLOG_FILES for f in files)
    return has_code, has_backlog


# {"責務":{"backlog_ids":"コミット本文の Backlog-Update 行から作業IDを集める"},"処理":["Backlog-Update 行を全部探す","各行を空白で分けて作業IDにする"],"引数":{"msg":"コミット本文"},"戻り値":{"ids":"作業IDの一覧（無ければ空）"},"副作用":"なし"}
def backlog_ids(msg):
    # 行の値を空白で分けて、全ての作業IDを一つの一覧にする。
    return [tok for value in BACKLOG_TRAILER.findall(msg) for tok in value.split()]


# {"責務":{"check_commit":"一つのコミットを分類し、必要な記録を確かめて一行の結果を作る"},"処理":["分類して対象外なら None を返す","コード・設計なら Implemented-By と model を確かめる","作業表なら Backlog-Update と作業IDを確かめる","問題があれば NG、無ければ OK の一行にする"],"引数":{"sha":"コミットの ID","files":"変更したファイルのパス一覧"},"戻り値":{"line":"出力する一行（対象外なら None）","ok":"記録が全て揃っていれば True"},"副作用":"git log を呼ぶ"}
def check_commit(sha, files):
    # 対象外のコミットは行を作らず、対象のコミットは OK か NG の一行を作る。
    has_code, has_backlog = classify(files)
    if not (has_code or has_backlog):
        return None, True
    msg = git("log", "-1", "--format=%B", sha)
    problems = []
    info = []
    if has_code:
        found = TRAILER.search(msg)
        if not found:
            problems.append("Implemented-By の記録が無い")
        elif found.group(1) not in ALLOWED:
            problems.append(f"model が許可外: {found.group(1)}")
        else:
            info.append(f"model={found.group(1)}")
    if has_backlog:
        ids = backlog_ids(msg)
        bad_ids = [i for i in ids if not ID_PATTERN.match(i)]
        if not ids:
            problems.append("Backlog-Update の記録が無い")
        elif bad_ids:
            problems.append(f"Backlog-Update の作業IDが不正: {' '.join(bad_ids)}")
        else:
            info.append("backlog=" + " ".join(ids))
    short = sha[:7]
    if problems:
        return f"NG {short} " + "; ".join(problems), False
    return f"OK {short} " + " ".join(info), True


def main():
    # origin/main より後のコミットを、古い順に調べる。
    base = "origin/main"
    shas = git("rev-list", "--reverse", f"{base}..HEAD").split()
    bad = 0
    for sha in shas:
        files = git("diff-tree", "--no-commit-id", "--name-only", "-r", sha).split()
        line, ok = check_commit(sha, files)
        if line is None:
            continue
        print(line)
        if not ok:
            bad += 1
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
