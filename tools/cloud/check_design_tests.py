#!/usr/bin/env python3
# 設計書の「仕様と試験の対応」の表に書いた試験の名前が、実際の試験にあるかを確かめる（U76）。
# {"責務":{"check_design_tests":"設計書の試験名（バッククォートの Test... や test_...）が、試験のファイルに実在するかを検査する"},
#  "処理":["設計書の表の中の、バッククォートで囲んだ名前を集める","試験のフォルダの .go と test_*.py の中に、その名前があるかを見る","無い名前を一覧にする"],
#  "引数":{"doc":"設計書のパス","tests":"試験のフォルダ（複数可）"},"戻り値":{"missing":"無い名前の一覧（list）"}}
import re
import sys
from pathlib import Path

NAME = re.compile(r"`((?:Test[A-Za-z0-9_]+)|(?:test_[a-z0-9_]+))`")


def table_names(doc_text):
    # {"責務":{"table_names":"「仕様と試験の対応」の表の中から試験名を集める"},"引数":{"doc_text":"設計書の全文"},"戻り値":{"names":"試験名の集合（set）"}}
    start = doc_text.find("### 仕様と試験の対応")
    if start < 0:
        return set()
    rest = doc_text[start:]
    end = rest.find("\n## ", 1)
    section = rest if end < 0 else rest[:end]
    return set(NAME.findall(section))


def check(doc, test_dirs):
    # {"責務":{"check":"設計書の試験名が、試験のフォルダのどれかに実在するかを検査する"},
    #  "処理":["試験の本文を全部読む","各名前を、本文の中で探す"],
    #  "引数":{"doc":"設計書のパス","test_dirs":"試験のフォルダの一覧"},"戻り値":{"missing":"無い名前の一覧（sorted list）"}}
    names = table_names(Path(doc).read_text(encoding="utf-8"))
    corpus = ""
    for d in test_dirs:
        for p in Path(d).rglob("*"):
            if p.suffix in (".go", ".py") and (p.name.endswith("_test.go") or p.name.startswith("test_")):
                corpus += p.read_text(encoding="utf-8")
    return sorted(n for n in names if n not in corpus)


def main(argv):
    # {"責務":{"main":"既定の設計書と試験の場所で検査し、無い名前があれば一覧を出して失敗にする"},"引数":{"argv":"引数の一覧"},"戻り値":{"code":"終了コード（int）"}}
    doc = argv[1] if len(argv) > 1 else "docs/design/first-language-model-training.md"
    dirs = argv[2:] or ["core/cmd/mods/train"]
    missing = check(doc, dirs)
    if missing:
        print("設計書にあるが試験に無い名前: " + ", ".join(missing))
        return 1
    print("設計書の試験名は、すべて試験に実在します")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
