# 利用者の年齢を 10〜80 の一様乱数（rand.int(10,80) 相当）で決め、人物像と利用者の資料へ書く。
# 既定の seed は固定（再現できる）。書き換えの対象は P001〜P100 の行だけ。
import random
import re
import sys

SEED = 20261213
PERSONAS = "docs/design/user-personas.md"
WANTS = "docs/design/user-wants.md"
ROW = re.compile(r"^\| (P\d{3}) \| (.+?) (\d+)(代|歳) \|")
HEAD = re.compile(r"^### (P\d{3}) (.+?) (\d+)(代|歳)$")


# {"責務":{"assign":"P001〜P100 の年齢を 10〜80 の乱数で決め、人物像と利用者の資料を書き換える"},
#  "処理":["seed 固定の乱数で 100 件の年齢を作る","人物像の表の 「NN代」を 「NN歳」へ置き換える","利用者の資料の見出しも同じ年齢に揃える","対象の行数を数え、100 件でなければ失敗にする"],
#  "引数":{"なし":"固定の文書を書き換える"},
#  "戻り値":{"型":"なし（件数を表示する）"},
#  "副作用":{"ファイル":"人物像と利用者の資料を書き換える"},
#  "エラー":"対象の行数が 100 件でない時は終了コード 1"}
def assign():
    rng = random.Random(SEED)
    ages = {f"P{i:03d}": rng.randint(10, 80) for i in range(1, 101)}
    changed_rows = 0
    with open(PERSONAS, encoding="utf-8") as f:
        lines = f.read().split("\n")
    for i, line in enumerate(lines):
        m = ROW.match(line)
        if not m:
            continue
        pid, job = m.group(1), m.group(2)
        lines[i] = line.replace(f"{job} {m.group(3)}{m.group(4)} |", f"{job} {ages[pid]}歳 |", 1)
        changed_rows += 1
    if changed_rows != 100:
        print(f"人物像の対象行が 100 件ではありません: {changed_rows}", file=sys.stderr)
        return 1
    with open(PERSONAS, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    with open(WANTS, encoding="utf-8") as f:
        wlines = f.read().split("\n")
    heads = 0
    for i, line in enumerate(wlines):
        m = HEAD.match(line)
        if not m:
            continue
        wlines[i] = f"### {m.group(1)} {m.group(2)} {ages[m.group(1)]}歳"
        heads += 1
    if heads != 100:
        print(f"利用者の資料の見出しが 100 件ではありません: {heads}", file=sys.stderr)
        return 1
    with open(WANTS, "w", encoding="utf-8") as f:
        f.write("\n".join(wlines))
    print(f"年齢を書きました: {len(ages)} 件（{min(ages.values())}〜{max(ages.values())} 歳）")
    return 0


if __name__ == "__main__":
    sys.exit(assign())
