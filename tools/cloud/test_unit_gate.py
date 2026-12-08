#!/usr/bin/env python3
# 量のゲート（unit_gate.sh）の判定を、一時的な git リポジトリで確かめる試験。
# 測定（unit_size.sh）だけを偽物にし、判定・候補表・証跡の追記は本物を使う。
# {"責務":{"UnitGateTest":"量のゲートが、測定と候補の量に応じて exit 0・2・3 を返し、判定を証跡に残すことを確かめる"},
#  "処理":["一時リポジトリに本物の unit_gate.sh と pick_units.py、偽の unit_size.sh と候補表を置く","測定の値と候補の量を変えて、終了コードと証跡を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く"}}
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


def make_repo(measured, backlog_rows):
    # {"責務":{"make_repo":"一時リポジトリに本物のゲートと候補の選び方、偽の測定、候補表を置く"},
    #  "処理":["git init と初回コミットをする","unit_gate.sh・pick_units.py を写す","測定が指定の行数を返す unit_size.sh を置く","候補表を書く"],
    #  "引数":{"measured":"偽の測定の行数","backlog_rows":"候補表の本文（TSV の行）"},"戻り値":"リポジトリのパス（Path）"}
    root = Path(tempfile.mkdtemp(prefix="unit-gate-test-"))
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
    size.write_text(f"#!/usr/bin/env bash\necho '追加: {measured} 削除: 0 合計: {measured} 行'\n", encoding="utf-8")
    size.chmod(0o755)
    gate = cloud / "unit_gate.sh"
    gate.chmod(0o755)
    (rules / "UNIT_BACKLOG.tsv").write_text(backlog_rows, encoding="utf-8")
    return root


def run_gate(root):
    # {"責務":{"run_gate":"一時リポジトリで量のゲートを一度動かし、終了コードと標準出力を返す"},
    #  "処理":["unit_gate.sh を実行する"],"引数":{"root":"リポジトリのパス"},"戻り値":"(終了コード, 標準出力)"}
    res = subprocess.run(["bash", str(root / "tools" / "cloud" / "unit_gate.sh")],
                         capture_output=True, text=True, cwd=root)
    return res.returncode, res.stdout


def last_evidence(root):
    # {"責務":{"last_evidence":"判定の証跡の最後の行を返す（無ければ空）"},
    #  "処理":["証跡のフォルダの中の TSV を読み、最後の行を返す"],"引数":{"root":"リポジトリのパス"},"戻り値":"最後の行（str）"}
    out = subprocess.run(["git", "-C", str(root), "rev-parse", "--git-dir"], capture_output=True, text=True).stdout.strip()
    files = sorted(Path(root, out, "unit", "evidence").glob("gate-*.tsv"))
    if not files:
        return ""
    lines = files[-1].read_text(encoding="utf-8").strip().splitlines()
    return lines[-1] if lines else ""


ROWS_LARGE = "# id\t順番\t見積もり行数\t作業\t設計書\nA\t1\t5000\t作業A\t.claude/cloud-rules/UNIT_BACKLOG.tsv\n"
ROWS_SMALL = "# id\t順番\t見積もり行数\t作業\t設計書\nA\t1\t100\t作業A\t.claude/cloud-rules/UNIT_BACKLOG.tsv\n"


class UnitGateTest(unittest.TestCase):
    # {"責務":{"UnitGateTest":"量のゲートの三つの判定（報告してよい・まだ足りない・候補が足りない）と証跡を確かめる"},
    #  "処理":["各場面で一時リポジトリを作り、後始末する"]}

    def setUp(self):
        # {"責務":{"setUp":"試験ごとに一時リポジトリの後始末を登録する"},"処理":["作ったフォルダを後で消す"]}
        self.roots = []

    def tearDown(self):
        # {"責務":{"tearDown":"試験で作った一時リポジトリを消す"},"処理":["登録されたフォルダを消す"]}
        for r in self.roots:
            shutil.rmtree(r, ignore_errors=True)

    def repo(self, measured, rows):
        # {"責務":{"repo":"後始末つきで一時リポジトリを作る"},"引数":{"measured":"偽の測定","rows":"候補表の本文"},"戻り値":"リポジトリのパス"}
        root = make_repo(measured, rows)
        self.roots.append(root)
        return root

    def test_enough_volume_passes_with_exit_0(self):
        # {"責務":{"test_enough_volume_passes_with_exit_0":"下限を超えた量は exit 0（報告してよい）になり、証跡に残ることを確かめる"}}
        root = self.repo(4000, ROWS_LARGE)
        code, out = run_gate(root)
        self.assertEqual(code, 0, out)
        self.assertIn("報告してよい", last_evidence(root))

    def test_short_volume_with_enough_candidates_is_exit_2(self):
        # {"責務":{"test_short_volume_with_enough_candidates_is_exit_2":"量が足りず候補が十分なら exit 2（続ける）になることを確かめる"}}
        root = self.repo(300, ROWS_LARGE)
        code, out = run_gate(root)
        self.assertEqual(code, 2, out)
        self.assertIn("まだ足りない", last_evidence(root))

    def test_short_candidates_is_exit_3(self):
        # {"責務":{"test_short_candidates_is_exit_3":"残りの必要量に対して候補が足りなければ exit 3（候補を足す）になることを確かめる"}}
        root = self.repo(300, ROWS_SMALL)
        code, out = run_gate(root)
        self.assertEqual(code, 3, out)
        self.assertIn("候補が足りない", last_evidence(root))


if __name__ == "__main__":
    unittest.main()
