#!/usr/bin/env python3
# 単位の開始スクリプト（unit_start.sh）の試験。基点・ループ数・有効の印が、.git の中に正しく残ることを確かめる。
# {"責務":{"UnitStartTest":"開始時に、今の HEAD を基点として記録し、ループ数を 0 にし、有効の印を付けることを確かめる"},
#  "処理":["一時リポジトリに本物の unit_start.sh を置き、コミットを作って実行する","基点・ループ数・有効の印を確かめる","二回目の開始でループ数が 0 に戻ることを確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く"}}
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


if __name__ == "__main__":
    unittest.main()
