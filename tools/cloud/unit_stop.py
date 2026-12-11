#!/usr/bin/env python3
# 停止フック: 単位が開始されていて量のゲートが通っていない間は、止まらせずに続けさせる。
# {"責務":{"main":"ゲートが exit 0 になるまで停止を止め、通ったら単位を終える"},
#  "処理":["単位が無効なら何もしない","unit_gate.sh を実行して結果を見る","exit 0 なら単位を終えて止まる",
#    "exit 2・3 なら、続けるよう理由を返す（ループ上限 60 回を超えたら止める）"],
#  "引数":[],"戻り値":[],"副作用":{"stdout":"停止を止める判断（JSON）","ファイル":"単位の状態（.git/unit）と背景待ちの印（.git/unit/bg_wait）"}}
import json
import subprocess
import sys
from pathlib import Path

LIMIT = 60


def git_dir(root):
    out = subprocess.run(["git", "-C", root, "rev-parse", "--git-dir"], capture_output=True, text=True)
    return Path(root, out.stdout.strip())


def main():
    root = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip()
    if not root:
        return
    state = git_dir(root) / "unit"
    if not (state / "active").exists():
        return
    # 背景の作業（長い試験など）の完了を待つ間は、停止を止めずに黙って終える。
    # 印（bg_wait）は tools/cloud/bg_wait.sh で付け外しする。ゲート自体は、印が無い停止で従来どおり判定する。
    if (state / "bg_wait").exists():
        return
    gate = subprocess.run([f"{root}/tools/cloud/unit_gate.sh"], capture_output=True, text=True, cwd=root)
    if gate.returncode == 0:
        (state / "active").unlink(missing_ok=True)
        return
    # 同じ判定の通知は、一度出したら繰り返さない（判定が変わった時だけ出す）。ゲート自体は変えない。
    import hashlib
    digest = hashlib.sha256(gate.stdout.encode("utf-8")).hexdigest()
    seen_file = state / "last_notice"
    if seen_file.exists() and seen_file.read_text().strip() == digest:
        return
    seen_file.write_text(digest)
    loops_file = state / "loops"
    loops = int(loops_file.read_text().strip() if loops_file.exists() else 0) + 1
    (state / "loops").write_text(str(loops))
    if loops > LIMIT:
        (state / "active").unlink(missing_ok=True)
        return
    reason = ("量のゲートが通っていません（unit_gate.sh の結果を見て続けてください）。\n"
              + gate.stdout[-1500:])
    print(json.dumps({"decision": "block", "reason": reason}, ensure_ascii=False))


if __name__ == "__main__":
    main()
