# 学習MODの op の検査。trainer.OPS の各 op が Go の入口（main.go の handler）と、試験（Python または Go）に載っているかを確かめる。
# {"責務":{"module":"op の対応漏れ（Go の入口・試験の無い op）を一覧にし、無ければ exit 0、あれば exit 1 を返す"},
#  "処理":["trainer.OPS の名前を読む（torch を読まないよう、ソースから正規表現で読む）","main.go の handler(\"op\") の名前を読む","試験のファイルに op の名前が現れるかを調べる","対応の無い op を表示する"],
#  "補足":"例外として、Go の入口で検査する試験（op_entry_reject_test.go）の一覧に入る op は試験済みとみなす。"}
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2] / "core" / "cmd" / "mods" / "train"


# {"責務":{"ops_in_trainer":"trainer.py の OPS の辞書から op の名前を読む"},"戻り値":"op の名前の集合"}
def ops_in_trainer():
    src = (ROOT / "trainer.py").read_text(encoding="utf-8")
    m = re.search(r"^OPS = \{(.*?)^\}", src, re.S | re.M)
    if not m:
        raise SystemExit("trainer.py に OPS が見つかりません")
    return set(re.findall(r'^\s*"([a-z0-9_]+)":', m.group(1), re.M))


# {"責務":{"ops_in_go":"main.go の handler(\"op\") から op の名前を読む"},"戻り値":"op の名前の集合"}
def ops_in_go():
    src = (ROOT / "main.go").read_text(encoding="utf-8")
    return set(re.findall(r'handler\("([a-z0-9_]+)"\)', src))


# {"責務":{"ops_with_tests":"試験のファイル（test_*.py と *_test.go）に名前が現れる op の集合を返す"},"戻り値":"op の名前の集合"}
def ops_with_tests(names):
    text = "\n".join(p.read_text(encoding="utf-8") for p in ROOT.glob("*test*.py"))
    text += "\n".join(p.read_text(encoding="utf-8") for p in ROOT.glob("*_test.go"))
    return {n for n in names if re.search(r"\b" + re.escape(n) + r"\b", text)}


# {"責務":{"main":"三つの対応を確かめ、問題の一覧を表示する。問題が無ければ 0、あれば 1 で終える"}}
def main():
    py = ops_in_trainer()
    go = ops_in_go()
    tested = ops_with_tests(py)
    problems = []
    for op in sorted(py - go):
        problems.append(f"Go の入口が無い: {op}")
    for op in sorted(py - tested):
        problems.append(f"試験に現れない: {op}")
    for op in sorted(go - py):
        problems.append(f"trainer.OPS に無い（Go の入口だけ）: {op}")
    if problems:
        print("\n".join(problems))
        return 1
    print(f"op の検査: 問題なし（{len(py)} 件）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
