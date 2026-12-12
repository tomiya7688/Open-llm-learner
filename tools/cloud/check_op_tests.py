#!/usr/bin/env python3
# 学習MODの op に試験があるかを検査する。trainer.OPS の登録（"名前": 関数 の行）を集め、どの試験にも名前が出てこない op を表示する。
# {"責務":{"module":"OPS に登録された op のうち、試験（test_*.py と *_test.go）に名前が現れないものを見つけ、無ければ exit 0、あれば exit 1 を返す"},
#  "処理":["trainer.py の OPS 辞書の範囲を読み、登録の行から op の名前を集める","test_*.py と *_test.go の本文を読み、op の名前が単語として現れるかを調べる","試験に現れない op を名前で表示する"],
#  "補足":"state のキー（best_state・gen_state・schedule_steps など）は op ではないので対象にしない。OPS 辞書の登録だけを見る。"}
import pathlib
import re
import sys

TRAIN = pathlib.Path(__file__).resolve().parents[2] / "core" / "cmd" / "mods" / "train"
# OPS 辞書の登録の行（インデントされた "名前": 関数 の行）
REGISTRATION = re.compile(r'^\s+"([a-z0-9_]+)"\s*:\s*\S.*$', re.M)


# {"責務":{"ops_registered":"trainer.py の OPS 辞書の範囲から op の名前を集める"},"引数":{},"戻り値":"op の名前の集合（set）"}
def ops_registered():
    # 処理: OPS = { から最初の行頭の } までを切り出し、登録の行だけを正規表現で拾う
    src = (TRAIN / "trainer.py").read_text(encoding="utf-8")
    m = re.search(r"^OPS = \{(.*?)^\}", src, re.S | re.M)
    if not m:
        raise SystemExit("trainer.py に OPS 辞書が見つかりません")
    return set(REGISTRATION.findall(m.group(1)))


# {"責務":{"test_text":"試験のファイル（test_*.py と *_test.go）の本文を一つにまとめて返す"},"戻り値":"試験の本文（str）"}
def test_text():
    # 処理: 対象の試験ファイルを読み、改行で連結する（読めないファイルは無いものとして扱わない＝そのまま例外）
    paths = sorted(TRAIN.glob("test_*.py")) + sorted(TRAIN.glob("*_test.go"))
    return "\n".join(p.read_text(encoding="utf-8") for p in paths)


# {"責務":{"ops_without_tests":"試験の本文に名前が単語として現れない op を返す"},"引数":{"names":"op の名前の集合"},"戻り値":"試験に現れない op の名前のリスト（ソート済み）"}
def ops_without_tests(names):
    # 処理: 名前ごとに単語境界つきで試験の本文を検索し、見つからないものを集める
    text = test_text()
    missing = [n for n in names if not re.search(r"\b" + re.escape(n) + r"\b", text)]
    return sorted(missing)


# {"責務":{"main":"OPS の登録を試験と突き合わせ、試験の無い op を表示して終了コードを返す"},
#  "処理":["OPS の登録を集める","試験に現れない op を求める","無ければ件数を表示して 0、あれば名前を一行ずつ表示して 1 を返す"],
#  "引数":[],"戻り値":"終了コード（0 は全ての op に試験あり、1 は試験の無い op あり）","副作用":{"stdout":"検査の結果"}}
def main():
    names = ops_registered()
    missing = ops_without_tests(names)
    if missing:
        print("\n".join(f"試験に現れない op: {n}" for n in missing))
        return 1
    print(f"op の検査: 問題なし（OPS の登録 {len(names)} 件すべてが試験に現れます）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
