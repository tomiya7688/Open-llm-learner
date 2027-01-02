# {"責務":{"main":"不要な大きい物を判定し、基準を満たす物だけ削除する（既定は見るだけ）"},
#  "引数":{"--apply":"指定時だけ削除する","--root":"調べる場所（繰り返し指定可）","--log":"削除の記録を書くファイル"},
#  "戻り値":{"終了コード":"0: 正常、1: 削除に失敗したものがある"},
#  "副作用":"--apply 時は基準を満たすファイルとフォルダを削除し、記録を追記する",
#  "補足":["判定は WORKFLOW §28 に従う: 再取得できる（取得元が残る）・リポジトリから参照が無い・scratch 配下は削除",
#          "再生成に学習が要る物は残す（報告のみ）"]}
import argparse
import os
import re
import subprocess
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MIN_BYTES = 50 * 1024 * 1024
SCRATCH_PARTS = ("/tmp/claude-0/", "/scratchpad")
URL_RE = re.compile(rb"https?://[^\s\"'<>]+")


# {"責務":{"size":"パスの大きさ（バイト）を返す"},"引数":{"path":"ファイルかフォルダ"},"戻り値":{"bytes":"合計"}}
def size(path):
    # ファイルならそのまま、フォルダなら中身を合計する
    if os.path.isfile(path):
        return os.path.getsize(path)
    total = 0
    for dp, _, fs in os.walk(path):
        for f in fs:
            try:
                total += os.path.getsize(os.path.join(dp, f))
            except OSError:
                pass
    return total


# {"責務":{"reproducible":"同じ場所の取得スクリプトや記録に取得元の URL があり、再取得できるかを見る"},
#  "引数":{"path":"ファイル"},"戻り値":{"ok":"再取得できる時 True","source":"見つけた取得元"}}
def reproducible(path):
    # 同じフォルダの取得スクリプト・ログに、このファイル名と URL が残っているかを見る
    d, name = os.path.dirname(path), os.path.basename(path)
    for f in os.listdir(d):
        if not (f.endswith(".sh") or f.endswith(".log") or f.endswith(".txt")):
            continue
        try:
            data = open(os.path.join(d, f), "rb").read(200000)
        except OSError:
            continue
        if name.encode() in data:
            # 名前を含む URL を優先する（無ければ取得元は確かめられない）
            for m in URL_RE.finditer(data):
                if name.encode() in m.group(0):
                    return True, m.group(0).decode(errors="replace")
    return False, ""


# {"責務":{"referenced":"リポジトリの中からこのパスの名前が参照されているかを見る"},
#  "引数":{"path":"パス"},"戻り値":{"ok":"参照されていれば True"}}
def referenced(path):
    # 名前が、リポジトリの追跡ファイル（.git を除く）に現れるかを見る
    name = os.path.basename(path.rstrip("/"))
    if not name:
        return False
    # フォルダは名前が汎用になりがち（llama.cpp など）。ソースの中の説明語と区別できないので、完全なパスだけを見る
    if os.path.isdir(path):
        name = path
    # 説明文（docs）は依存ではないので数えない。コード・設定だけを見る
    # 説明文（docs・コメント行・URL の中の名前）は依存ではないので数えない。コード・設定の行だけを見る
    r = subprocess.run(["git", "-C", REPO, "grep", "-n", "-F", "--", name, "--",
                        ":(exclude)docs", ":(exclude).claude/cloud-rules"],
                       capture_output=True, text=True)
    for line in r.stdout.splitlines():
        text = line.split(":", 2)[-1].strip()
        if text.startswith(("#", "//", "*", "/*")) or "http" in text:
            continue
        return True
    return False


# {"責務":{"judge":"一つの候補について、削除するか残すかと理由を決める"},
#  "引数":{"path":"候補のパス"},"戻り値":{"action":"delete または keep","reason":"理由"}}
def judge(path):
    if referenced(path):
        return "keep", "リポジトリから参照がある"
    ok, src = reproducible(path)
    in_scratch = any(p in path for p in SCRATCH_PARTS)
    if in_scratch:
        return "delete", "scratch 配下で、リポジトリから参照が無い"
    if ok:
        return "delete", "再取得できる（取得元: " + src[:80] + "）"
    return "keep", "再取得の手段が確かめられない（報告のみ）"


# {"責務":{"scan":"調べる場所から、大きい候補（ファイルまたはフォルダ）を集める"},
#  "引数":{"roots":"調べる場所のリスト"},"戻り値":{"items":"(パス, 大きさ) のリスト"}}
def scan(roots):
    items = []
    for root in roots:
        if not os.path.exists(root):
            continue
        for entry in os.scandir(root):
            # セッション本体の置き場（名前が - で始まる）は触らない
            if entry.name.startswith("-") or entry.name in ("s", "tasks"):
                continue
            s = size(entry.path)
            if s >= MIN_BYTES:
                items.append((entry.path, s))
    return sorted(items, key=lambda x: -x[1])


# {"責務":{"main":"候補を判定し、--apply 時だけ削除して記録を書く"},
#  "引数":{"argv":"コマンドライン引数（省略時は sys.argv）"},"戻り値":{"終了コード":"0 または 1"}}
def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--root", action="append", default=[])
    ap.add_argument("--log", default="")
    a = ap.parse_args(argv)
    roots = a.root or ["/tmp/claude-0", "/home/user/models", "/home/user/build",
                       "/home/user/runtimes", "/home/user/strata-models"]
    rc = 0
    for path, s in scan(roots):
        action, reason = judge(path)
        print(f"{action:6} {s/1048576:9.1f} MB  {path}  [{reason}]")
        if a.apply and action == "delete":
            try:
                if os.path.isdir(path):
                    subprocess.run(["rm", "-rf", "--", path], check=True)
                else:
                    os.remove(path)
                if a.log:
                    with open(a.log, "a", encoding="utf-8") as f:
                        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')}\t{path}\t{reason}\n")
            except Exception as e:  # 削除に失敗したものは記録し、終了コードを 1 にする
                print(f"削除に失敗: {path}: {e}", file=sys.stderr)
                rc = 1
    return rc


if __name__ == "__main__":
    sys.exit(main())
