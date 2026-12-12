#!/usr/bin/env python3
# 作業候補表（UNIT_BACKLOG.tsv）の形を検査する。列の数・id の重複・順番と見積もりの数字・設計書の実在を確かめる。
# {"責務":{"main":"候補表の各行が、単位の選び方（pick_units.py）と量のゲートで使える形かを確かめる"},
#  "処理":["空行と # の行を飛ばす","列を id・順番・見積もり・作業・設計書の五つに分けて検査する","完了表（UNIT_BACKLOG_DONE.tsv）と同じ id が候補表に残っていないかを確かめる","問題を全て表示し、一つでもあれば非ゼロで終わる"],
#  "引数":{"path":"候補表（既定 .claude/cloud-rules/UNIT_BACKLOG.tsv）"},"戻り値":"終了コード（0 は問題なし、1 は問題あり）"}
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT = ROOT / ".claude/cloud-rules/UNIT_BACKLOG.tsv"
DONE = ROOT / ".claude/cloud-rules/UNIT_BACKLOG_DONE.tsv"


def check(path):
    # {"責務":{"check":"候補表を読み、見つかった問題を文字列のリストにして返す"},
    #  "処理":["行ごとに列を分けて確かめる","id の重複と設計書の実在を確かめる"],
    #  "引数":{"path":"候補表のパス"},"戻り値":"問題の文字列のリスト"}
    problems = []
    seen = set()
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip() or line.startswith("#"):
            continue
        cols = line.split("\t")
        if len(cols) != 5:
            problems.append(f"{number}行目: 列が 5 つではありません（{len(cols)} 列）")
            continue
        uid, order, lines, title, doc = cols
        if uid in seen:
            problems.append(f"{number}行目: id が重複しています: {uid}")
        seen.add(uid)
        if not order.isdigit():
            problems.append(f"{number}行目: 順番が数字ではありません: {order}")
        if not lines.isdigit() or int(lines) <= 0:
            problems.append(f"{number}行目: 見積もりが正の数字ではありません: {lines}")
        if not title.strip():
            problems.append(f"{number}行目: 作業の説明が空です")
        if not (ROOT / doc).exists():
            problems.append(f"{number}行目: 設計書が見つかりません: {doc}")
    return problems


def row_ids(path):
    # {"責務":{"row_ids":"表の本文の行から id（先頭の列）を集める"},
    #  "処理":["空行と # の行を飛ばす","先頭の列を id として集める"],
    #  "引数":{"path":"表のパス"},"戻り値":"id の集合（set）"}
    ids = set()
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        ids.add(line.split("\t")[0])
    return ids


def check_done_overlap(backlog, done):
    # {"責務":{"check_done_overlap":"同じ id が候補表と完了表の両方に残っていないかを確かめる"},
    #  "処理":["完了表が無ければ何もしない（比べる相手が無い）","両方の id の集合の共通部分を求め、id ごとに一行の理由を作る"],
    #  "引数":{"backlog":"候補表のパス","done":"完了表のパス"},"戻り値":"問題の文字列のリスト（無ければ空）"}
    if not Path(done).exists():
        return []
    both = sorted(row_ids(backlog) & row_ids(done))
    return [f"id が候補表と完了表の両方にあります: {uid}（完了した作業は候補表から消してください）" for uid in both]


def check_done_table(done):
    # {"責務":{"check_done_table":"完了表の中だけを見て、列の数の誤りと id の重複（完了表の側だけに残った重複）を集める"},
    #  "処理":["完了表が無ければ何もしない","空行と # の行を飛ばし、列の数を確かめる","同じ id が二度出たら、その行を一行の理由にする"],
    #  "引数":{"done":"完了表のパス"},"戻り値":"注意の文字列のリスト（無ければ空）"}
    if not Path(done).exists():
        return []
    notes = []
    seen = set()
    for number, line in enumerate(Path(done).read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip() or line.startswith("#"):
            continue
        cols = line.split("\t")
        if len(cols) != 5:
            notes.append(f"完了表 {number}行目: 列が 5 つではありません（{len(cols)} 列）")
        if cols[0] in seen:
            notes.append(f"完了表 {number}行目: id が完了表の中で重複しています: {cols[0]}")
        seen.add(cols[0])
    return notes


def main():
    # {"責務":{"main":"候補表を検査し、結果を表示して終了コードを返す"},
    #  "処理":["引数の候補表（無ければ既定）を検査する","完了表との id の重複を検査する","完了表だけの注意（列の数・重複）を警告として表示する（終了コードは変えない）","問題があれば一行ずつ表示して 1 で終わる"],
    #  "引数":[],"戻り値":[],"副作用":{"stdout":"検査の結果"}}
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT
    problems = check(path) + check_done_overlap(path, DONE)
    for note in check_done_table(DONE):
        print("警告: " + note)
    if problems:
        print("\n".join(problems))
        return 1
    print(f"候補表の検査: 問題なし（{path.name}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
