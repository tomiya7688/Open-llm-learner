#!/usr/bin/env python3
# 実装の委任を検査する。origin/main より後の実装コミットに、実装したサブエージェントの種類と model の記録があるかを確かめる。
# {"責務":{"main":"実装コミットに Implemented-By の記録が無い、または model が haiku・sonnet・opus 以外なら失敗させる"},
#  "処理":["origin/main..HEAD の各コミットを列挙する","コードや設計書を変えたコミットだけを対象にする","対象のコミット本文に Implemented-By 行があるか確かめる","model は haiku・sonnet・opus のいずれかに限る"],
#  "引数":[],"戻り値":["exit 0 全て記録あり","exit 1 記録の無いコミットがある"],
#  "副作用":{"標準出力":"検査の結果を一行ずつ出す"}}
import re
import subprocess
import sys

ALLOWED = {"haiku", "sonnet", "opus"}
CODE_PREFIXES = ("core/", "tools/", "docs/", ".claude/cloud-rules/")
TRAILER = re.compile(r"^Implemented-By: subagent model=(\w+)\s*$", re.MULTILINE)


def git(*args):
    # git の出力を文字列で返す。失敗したら例外にする。
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def main():
    # origin/main より後のコミットを、古い順に調べる。
    base = "origin/main"
    shas = git("rev-list", "--reverse", f"{base}..HEAD").split()
    bad = 0
    for sha in shas:
        files = git("diff-tree", "--no-commit-id", "--name-only", "-r", sha).split()
        if not any(f.startswith(CODE_PREFIXES) for f in files):
            continue
        msg = git("log", "-1", "--format=%B", sha)
        found = TRAILER.search(msg)
        short = sha[:7]
        if not found:
            print(f"NG {short} Implemented-By の記録が無い")
            bad += 1
        elif found.group(1) not in ALLOWED:
            print(f"NG {short} model が許可外: {found.group(1)}")
            bad += 1
        else:
            print(f"OK {short} model={found.group(1)}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
