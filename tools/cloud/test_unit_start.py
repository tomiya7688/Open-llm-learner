#!/usr/bin/env python3
# 単位の開始スクリプト（unit_start.sh）の試験。基点・ループ数・有効の印が、.git の中に正しく残ることを確かめる。
# {"責務":{"UnitStartTest":"開始時に、今の HEAD を基点として記録し、ループ数を 0 にし、有効の印を付けることを確かめる"},
#  "処理":["一時リポジトリに本物の unit_start.sh を置き、コミットを作って実行する","基点・ループ数・有効の印を確かめる","二回目の開始でループ数が 0 に戻ることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く"}}
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


def git(root, *args):
    # {"責務":{"git":"一時リポジトリで git を一つ動かし、標準出力を返す"},
    #  "処理":["作者を固定して実行し、失敗したら例外にする"],"引数":{"root":"リポジトリ","args":"git の引数"},"戻り値":"標準出力（str）"}
    res = subprocess.run(["git", "-C", str(root), "-c", "user.email=t@example.invalid", "-c", "user.name=t", *args],
                         capture_output=True, text=True, check=True)
    return res.stdout.strip()


class UnitStartTest(unittest.TestCase):
    # {"責務":{"UnitStartTest":"開始スクリプトが状態を正しく残すことを確かめる"},"処理":["一時リポジトリを作り、後始末する"]}

    def setUp(self):
        # {"責務":{"setUp":"コミットのある一時リポジトリに、本物の開始スクリプトを置く"},
        #  "処理":["git init と初回コミットをする","unit_start.sh を写す"]}
        self.root = Path(tempfile.mkdtemp(prefix="unit-start-test-"))
        git(self.root, "init", "-q")
        git(self.root, "commit", "-q", "--allow-empty", "-m", "基点")
        (self.root / "tools" / "cloud").mkdir(parents=True)
        shutil.copy(HERE / "unit_start.sh", self.root / "tools" / "cloud" / "unit_start.sh")
        (self.root / "tools" / "cloud" / "unit_start.sh").chmod(0o755)

    def tearDown(self):
        # {"責務":{"tearDown":"一時リポジトリを消す"},"処理":["作ったフォルダを消す"]}
        shutil.rmtree(self.root, ignore_errors=True)

    def start(self):
        # {"責務":{"start":"開始スクリプトを一度動かし、結果の終了コードを返す"},
        #  "処理":["unit_start.sh を実行する"],"戻り値":"終了コード（int）"}
        res = subprocess.run(["bash", str(self.root / "tools" / "cloud" / "unit_start.sh")],
                             capture_output=True, text=True, cwd=self.root)
        return res.returncode

    def state_dir(self):
        # {"責務":{"state_dir":"一時リポジトリの単位の状態フォルダを返す"},"戻り値":"状態フォルダ（Path）"}
        return Path(self.root, git(self.root, "rev-parse", "--git-dir"), "unit")

    def test_records_head_as_base_and_activates(self):
        # {"責務":{"test_records_head_as_base_and_activates":"今の HEAD が基点として残り、有効の印が付くことを確かめる"}}
        self.assertEqual(self.start(), 0)
        state = self.state_dir()
        self.assertEqual((state / "base").read_text().strip(), git(self.root, "rev-parse", "HEAD"))
        self.assertTrue((state / "active").exists())
        self.assertEqual((state / "loops").read_text().strip(), "0")

    def test_restart_resets_loop_count(self):
        # {"責務":{"test_restart_resets_loop_count":"次の開始でループ数が 0 に戻り、基点は新しい HEAD になることを確かめる"}}
        self.start()
        state = self.state_dir()
        (state / "loops").write_text("17")
        git(self.root, "commit", "-q", "--allow-empty", "-m", "次の変更")
        self.assertEqual(self.start(), 0)
        self.assertEqual((state / "loops").read_text().strip(), "0")
        self.assertEqual((state / "base").read_text().strip(), git(self.root, "rev-parse", "HEAD"))


class UnitGateBaseTest(unittest.TestCase):
    # {"責務":{"UnitGateBaseTest":"量のゲート（unit_gate.sh）の基点の扱いを、一時リポジトリで確かめる"},
    #  "処理":["一時リポジトリに開始・ゲート・量の計測の各スクリプトを写す","基点が無い時（origin/main も無い）の動きを確かめる","開始で記録した基点が使われることを確かめる"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く（実リポジトリの .git/unit には触れない）"}}

    def setUp(self):
        # {"責務":{"setUp":"コミットのある一時リポジトリに、本物の開始・ゲート・計測のスクリプトを置く"},
        #  "処理":["git init と初回コミットをする","tools/cloud に四つのスクリプトを写す","候補表は置かない（候補が無い時の判定を確かめるため）"]}
        self.root = Path(tempfile.mkdtemp(prefix="unit-gate-base-test-"))
        git(self.root, "init", "-q")
        git(self.root, "commit", "-q", "--allow-empty", "-m", "基点")
        self.cloud = self.root / "tools" / "cloud"
        self.cloud.mkdir(parents=True)
        for name in ("unit_start.sh", "unit_gate.sh", "unit_size.sh", "pick_units.py"):
            shutil.copy(HERE / name, self.cloud / name)
            (self.cloud / name).chmod(0o755)

    def tearDown(self):
        # {"責務":{"tearDown":"一時リポジトリを消す"},"処理":["作ったフォルダを消す"]}
        shutil.rmtree(self.root, ignore_errors=True)

    def run_script(self, name, *args):
        # {"責務":{"run_script":"一時リポジトリの tools/cloud のスクリプトを動かし、終了コードと標準出力を返す"},
        #  "処理":["GIT_DIR など親の git の指定を外して実行する"],"引数":{"name":"スクリプト名","args":"引数"},"戻り値":"(終了コード, 標準出力)"}
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        res = subprocess.run(["bash", str(self.cloud / name), *args], capture_output=True, text=True,
                             cwd=self.root, env=env)
        return res.returncode, res.stdout

    def evidence(self):
        # {"責務":{"evidence":"判定の証跡（.git/unit/evidence）の行を読む"},"戻り値":"行のリスト（各行は列のリスト）"}
        rows = []
        for path in sorted(Path(self.root, ".git", "unit", "evidence").glob("gate-*.tsv")):
            rows += [line.split("\t") for line in path.read_text(encoding="utf-8").splitlines() if line]
        return rows

    def test_gate_without_base_uses_origin_main_and_reports_unknown(self):
        # {"責務":{"test_gate_without_base_uses_origin_main_and_reports_unknown":"基点が無く origin/main も無いとき、計測は 0 行で候補不足（終了 3）になり、基点は unknown と記録されることを確かめる"},
        #  "処理":["基点の記録が無いままゲートを動かす","終了コード 3 と候補不足の表示を確かめる","証跡の基点が unknown、計測が 0 行であることを確かめる"]}
        code, out = self.run_script("unit_gate.sh")
        self.assertEqual(code, 3, out)
        self.assertIn("候補が足りません", out)
        self.assertFalse(Path(self.root, ".git", "unit", "base").exists())
        rows = self.evidence()
        self.assertEqual(len(rows), 1, rows)
        self.assertEqual(rows[0][2], "unknown")
        self.assertEqual(rows[0][3], "0")
        self.assertEqual(rows[0][6], "候補が足りない")

    def test_gate_uses_base_recorded_by_start(self):
        # {"責務":{"test_gate_uses_base_recorded_by_start":"開始で記録した基点から量を数え、証跡の基点の短い ID がその基点と一致することを確かめる"},
        #  "処理":["開始して基点を記録する","基点の後に 100 行のファイルをコミットする","ゲートを動かし、計測が 100 行で基点の ID が一致することを確かめる"]}
        self.assertEqual(self.run_script("unit_start.sh")[0], 0)
        base = git(self.root, "rev-parse", "HEAD")
        (self.root / "new.txt").write_text("".join(f"{i}\n" for i in range(100)), encoding="utf-8")
        git(self.root, "add", "new.txt")
        git(self.root, "commit", "-q", "-m", "変更")
        code, out = self.run_script("unit_gate.sh")
        self.assertEqual(code, 3, out)  # 候補表が無いので、足りない分を候補で埋められない
        rows = self.evidence()
        self.assertEqual(len(rows), 1, rows)
        self.assertNotEqual(rows[0][2], "unknown")
        self.assertTrue(base.startswith(rows[0][2]), (rows[0][2], base))
        self.assertEqual(rows[0][3], "100")


if __name__ == "__main__":
    unittest.main()
