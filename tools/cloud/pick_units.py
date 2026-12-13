#!/usr/bin/env python3
# 作業候補（UNIT_BACKLOG.tsv）から、一回の作業単位にまとめる候補を順番に選ぶ。
# {"責務":{"main":"見積もり行数の合計が目安（既定 5000）に近づくまで、順番どおりに候補を選ぶ"},
#  "処理":["候補の見積もりを足す","目安の 80% を超えたら、次の候補を足すかを決める（超えても上限の 120% まで）","選んだ候補と合計を表示する"],
#  "引数":{"path":"候補の TSV（既定 .claude/cloud-rules/UNIT_BACKLOG.tsv）","target":"目安の行数（既定 5000）"}}
import sys
from pathlib import Path

DEFAULT = Path(__file__).resolve().parents[2] / ".claude/cloud-rules/UNIT_BACKLOG.tsv"


def load(path):
    # 空行と # の行は読まない。列は 順番・見積もり行数・作業・設計書
    items = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        cols = line.split("\t")
        if len(cols) != 5:
            raise SystemExit(f"列の数が違います（5列必要）: {line[:60]}")
        items.append({"id": cols[0], "order": int(cols[1]), "lines": int(cols[2]),
                      "title": cols[3], "doc": cols[4]})
    return sorted(items, key=lambda i: i["order"])


def pick(items, target):
    # 合計を目安の 80% まで順に足し、それ以降は上限（120%）を超えない候補だけ足す
    chosen, total = [], 0
    for item in items:
        if total >= target * 0.8:
            if total + item["lines"] > target * 1.2:
                continue
        chosen.append(item)
        total += item["lines"]
        if total >= target:
            break
    return chosen, total


# {"責務":{"main":"引数の候補と目安を読み、選んだ候補と合計を表示する。目安が 1 未満なら止める"},
#  "処理":["引数の既定を補う","目安が 1 未満なら SystemExit で拒否する（0 で割る前に止める）","候補を選び、結果を表示する"],
#  "引数":{"argv":"sys.argv（候補のパス・目安）"},"戻り値":"なし（終了コードで結果を返す）",
#  "エラー":{"SystemExit":"目安が 1 未満の時（理由を標準エラーへ書く）"}}
def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
    target = int(sys.argv[2]) if len(sys.argv) > 2 else 5000
    if target < 1:
        raise SystemExit("目安の行数は 1 以上にしてください")
    chosen, total = pick(load(path), target)
    for item in chosen:
        print(f"{item['id']}\t{item['lines']}\t{item['title']}\t{item['doc']}")
    print(f"合計見積もり: {total} 行（目安 {target} 行の {total * 100 // target}%）")
    if total < target * 0.8:
        print("注意: 候補が足りません。候補を追加してから作業を選んでください。")
        sys.exit(2)


if __name__ == "__main__":
    main()
