#!/usr/bin/env python3
# 量のゲート（unit_gate.sh）が表示する「候補の見積もり合計」と、作業表の 3 列目（見積もり行数）の合計が一致することを確かめる試験。
# 測定（unit_size.sh）だけを偽物にし、候補の合計の計算と表示は本物の unit_gate.sh・pick_units.py を使う。
# {"責務":{"UnitGateSumTest":"unit_gate.sh の候補の見積もり合計が、作業表の見積もり行数の合計と一致し、食い違いを検出できることを確かめる"},
#  "処理":["一時リポジトリに本物の unit_gate.sh と pick_units.py、偽の unit_size.sh と作業表を置く","unit_gate.sh を実行し、表示された候補の見積もり合計を取り出す","作業表の 3 列目の合計と比べる"],
#  "補足":"候補をすべて含めるため、目安（target）は候補の合計より十分大きい値にする。pick_units.py は目安に届いた時点で候補の選択を止めるため。",
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く"}}
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REAL_BACKLOG = HERE.parents[1] / ".claude" / "cloud-rules" / "UNIT_BACKLOG.tsv"
# 候補をすべて選ぶための目安（候補の合計よりずっと大きい値）
ALL_ROWS_TARGET = "1000000"
TOTAL_RE = re.compile(r"候補の見積もり合計: (\d+) 行")


def make_repo(backlog_text):
    # {"責務":{"make_repo":"一時リポジトリに本物の unit_gate.sh と pick_units.py、偽の unit_size.sh、作業表を置く"},
    #  "処理":["git init と初回コミットをする","unit_gate.sh・pick_units.py を写す","測定が 0 を返す unit_size.sh を置く","作業表を書く"],
    #  "引数":{"backlog_text":"作業表の全文（TSV）"},"戻り値":"リポジトリのパス（Path）"}
    root = Path(tempfile.mkdtemp(prefix="unit-gate-sum-test-"))
    subprocess.run(["git", "-C", str(root), "init", "-q"], check=True)
    subprocess.run(["git", "-C", str(root), "-c", "user.email=t@example.invalid", "-c", "user.name=t",
                    "commit", "-q", "--allow-empty", "-m", "init"], check=True)
    cloud = root / "tools" / "cloud"
    cloud.mkdir(parents=True)
    rules = root / ".claude" / "cloud-rules"
    rules.mkdir(parents=True)
    shutil.copy(HERE / "unit_gate.sh", cloud / "unit_gate.sh")
    shutil.copy(HERE / "pick_units.py", cloud / "pick_units.py")
    size = cloud / "unit_size.sh"
    size.write_text("#!/usr/bin/env bash\necho '追加: 0 削除: 0 合計: 0 行'\n", encoding="utf-8")
    size.chmod(0o755)
    (cloud / "unit_gate.sh").chmod(0o755)
    (rules / "UNIT_BACKLOG.tsv").write_text(backlog_text, encoding="utf-8")
    return root


def gate_total(root, target):
    # {"責務":{"gate_total":"一時リポジトリで unit_gate.sh を動かし、表示された候補の見積もり合計を返す"},
    #  "処理":["unit_gate.sh に目安を渡して実行する","出力から「候補の見積もり合計: N 行」の N を取り出す"],
    #  "引数":{"root":"リポジトリのパス","target":"目安の行数（文字列）"},"戻り値":"候補の見積もり合計（int。表示が無ければ例外）"}
    res = subprocess.run(["bash", str(root / "tools" / "cloud" / "unit_gate.sh"), "origin/main", target],
                         capture_output=True, text=True, cwd=root)
    m = TOTAL_RE.search(res.stdout)
    if not m:
        raise AssertionError(f"候補の見積もり合計の表示が見つかりません:\n{res.stdout}\n{res.stderr}")
    return int(m.group(1))


def table_sum(backlog_text):
    # {"責務":{"table_sum":"作業表の 3 列目（見積もり行数）を、# の行と空行を除いて合計する"},
    #  "処理":["行ごとに # と空行を飛ばす","タブで分けて 3 列目を整数にして足す"],
    #  "引数":{"backlog_text":"作業表の全文（TSV）"},"戻り値":"見積もり行数の合計（int）"}
    total = 0
    for line in backlog_text.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        total += int(line.split("\t")[2])
    return total


class UnitGateSumTest(unittest.TestCase):
    # {"責務":{"UnitGateSumTest":"候補の見積もり合計が作業表の見積もり行数の合計と一致することを確かめる"},
    #  "処理":["一時リポジトリで unit_gate.sh を動かし、表示の数字と表の合計を比べる"]}

    def setUp(self):
        # {"責務":{"setUp":"作ったリポジトリを後で消す登録をする"},"処理":["作業フォルダの一覧を空にする"]}
        self.roots = []

    def tearDown(self):
        # {"責務":{"tearDown":"一時リポジトリを消す"},"処理":["作ったリポジトリを一つずつ消す"]}
        for root in self.roots:
            shutil.rmtree(root, ignore_errors=True)

    def make(self, text):
        # {"責務":{"make":"一時リポジトリを作り、後で消す登録をする"},"引数":{"text":"作業表の全文"},"戻り値":"リポジトリのパス（Path）"}
        root = make_repo(text)
        self.roots.append(root)
        return root

    def test_small_table_sum_matches_gate(self):
        # {"責務":{"test_small_table_sum_matches_gate":"小さな作業表で、ゲートの候補の合計が表の合計と一致することを確かめる"}}
        text = ("# id\t順番\t見積もり行数\t作業\t設計書\n"
                "A\t1\t300\t作業A\t.claude/cloud-rules/UNIT_BACKLOG.tsv\n"
                "B\t2\t450\t作業B\t.claude/cloud-rules/UNIT_BACKLOG.tsv\n"
                "C\t3\t250\t作業C\t.claude/cloud-rules/UNIT_BACKLOG.tsv\n")
        root = self.make(text)
        self.assertEqual(gate_total(root, ALL_ROWS_TARGET), table_sum(text))
        self.assertEqual(table_sum(text), 1000)

    def test_real_backlog_sum_matches_gate(self):
        # {"責務":{"test_real_backlog_sum_matches_gate":"実際の作業表でも、ゲートの候補の合計が表の合計と一致することを確かめる"}}
        text = REAL_BACKLOG.read_text(encoding="utf-8")
        root = self.make(text)
        self.assertEqual(gate_total(root, ALL_ROWS_TARGET), table_sum(text))


    def test_sum_over_target_breaks_the_premise_unless_target_is_raised(self):
        # {"責務":{"test_sum_over_target_breaks_the_premise_unless_target_is_raised":"候補の合計が目安（5000）を超える時、目安が 5000 のままだとゲートの合計が表の合計より小さくなり（前提が崩れ）、目安を大きくすると一致することを確かめる"}}
        text = ("# id\t順番\t見積もり行数\t作業\t設計書\n"
                "A\t1\t3000\t作業A\t.claude/cloud-rules/UNIT_BACKLOG.tsv\n"
                "B\t2\t3000\t作業B\t.claude/cloud-rules/UNIT_BACKLOG.tsv\n"
                "C\t3\t3000\t作業C\t.claude/cloud-rules/UNIT_BACKLOG.tsv\n")
        root = self.make(text)
        total = table_sum(text)
        self.assertGreater(total, 5000)
        self.assertLess(gate_total(root, "5000"), total)  # 目安に届いた時点で選択が止まるため、表の合計より小さい
        self.assertEqual(gate_total(root, ALL_ROWS_TARGET), total)

    def test_real_backlog_sum_is_below_all_rows_target(self):
        # {"責務":{"test_real_backlog_sum_is_below_all_rows_target":"実際の作業表の合計が ALL_ROWS_TARGET より小さい（全候補を含める前提が保たれている）ことを確かめる"}}
        self.assertLess(table_sum(REAL_BACKLOG.read_text(encoding="utf-8")), int(ALL_ROWS_TARGET))


if __name__ == "__main__":
    unittest.main()
