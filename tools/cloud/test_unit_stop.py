#!/usr/bin/env python3
# 停止フック（unit_stop.py）の判定を、一時的な git リポジトリで確かめる試験。
# {"責務":{"UnitStopTest":"停止フックが、単位の状態とゲートの結果に応じて止めるか続けさせるかを正しく判定することを確かめる"},
#  "処理":["一時リポジトリに unit_stop.py と偽の unit_gate.sh を置く","状態（active・loops）と偽ゲートの終了コードを変えて実行し、出力と状態を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く"}}
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
STOP = HERE / "unit_stop.py"


def make_repo(gate_exit):
    # {"責務":{"make_repo":"一時 git リポジトリを作り、偽の unit_gate.sh を指定の終了コードで返すように置く"},
    #  "処理":["git init する","tools/cloud に unit_stop.py と偽ゲートを置く","作業ツリーの場所を返す"],
    #  "引数":{"gate_exit":"偽ゲートが返す終了コード"},"戻り値":"リポジトリのパス（Path）"}
    root = Path(tempfile.mkdtemp(prefix="unit-stop-test-"))
    subprocess.run(["git", "-C", str(root), "init", "-q"], check=True)
    cloud = root / "tools" / "cloud"
    cloud.mkdir(parents=True)
    shutil.copy(STOP, cloud / "unit_stop.py")
    gate = cloud / "unit_gate.sh"
    gate.write_text(f"#!/usr/bin/env bash\necho 偽のゲート\nexit {gate_exit}\n", encoding="utf-8")
    gate.chmod(0o755)
    return root


def unit_dir(root):
    # {"責務":{"unit_dir":"一時リポジトリの単位の状態フォルダ（.git/unit）を作って返す"},
    #  "処理":["git dir を求めて unit を作る"],"引数":{"root":"リポジトリのパス"},"戻り値":"状態フォルダのパス（Path）"}
    out = subprocess.run(["git", "-C", str(root), "rev-parse", "--git-dir"], capture_output=True, text=True).stdout.strip()
    state = Path(root, out, "unit")
    state.mkdir(parents=True, exist_ok=True)
    return state


def run_stop(root):
    # {"責務":{"run_stop":"一時リポジトリで停止フックを一度動かし、標準出力を返す"},
    #  "処理":["unit_stop.py を実行する"],"引数":{"root":"リポジトリのパス"},"戻り値":"標準出力（str）"}
    res = subprocess.run([sys.executable, str(root / "tools" / "cloud" / "unit_stop.py")],
                         capture_output=True, text=True, cwd=root)
    return res.stdout


class UnitStopTest(unittest.TestCase):
    # {"責務":{"UnitStopTest":"停止フックの判定（未開始・ゲート通過・ゲート未通過・ループ上限）を一つずつ確かめる"},
    #  "処理":["各場面で一時リポジトリを作り、後始末する"]}

    def setUp(self):
        # {"責務":{"setUp":"試験ごとに一時リポジトリの後始末を登録する"},"処理":["作ったフォルダを後で消す"]}
        self.roots = []

    def tearDown(self):
        # {"責務":{"tearDown":"試験で作った一時リポジトリを消す"},"処理":["登録されたフォルダを消す"]}
        for r in self.roots:
            shutil.rmtree(r, ignore_errors=True)

    def repo(self, gate_exit):
        # {"責務":{"repo":"後始末つきで一時リポジトリを作る"},"引数":{"gate_exit":"偽ゲートの終了コード"},"戻り値":"リポジトリのパス"}
        root = make_repo(gate_exit)
        self.roots.append(root)
        return root

    def test_inactive_unit_does_nothing(self):
        # {"責務":{"test_inactive_unit_does_nothing":"単位が開始されていなければ、何も出さず止めることを確かめる"}}
        root = self.repo(gate_exit=2)
        unit_dir(root)
        self.assertEqual(run_stop(root), "")

    def test_gate_pass_ends_unit(self):
        # {"責務":{"test_gate_pass_ends_unit":"ゲートが通れば単位を終え（active を消し）、止めることを確かめる"}}
        root = self.repo(gate_exit=0)
        state = unit_dir(root)
        (state / "active").touch()
        self.assertEqual(run_stop(root), "")
        self.assertFalse((state / "active").exists())

    def test_gate_fail_blocks_and_counts_loop(self):
        # {"責務":{"test_gate_fail_blocks_and_counts_loop":"ゲートが通らなければ止めずに続けさせ、ループ数を一つ増やすことを確かめる"}}
        import json
        root = self.repo(gate_exit=2)
        state = unit_dir(root)
        (state / "active").touch()
        (state / "loops").write_text("0")
        out = run_stop(root)
        decision = json.loads(out)
        self.assertEqual(decision["decision"], "block")
        self.assertIn("偽のゲート", decision["reason"])
        self.assertEqual((state / "loops").read_text(), "1")
        self.assertTrue((state / "active").exists())

    def test_loop_limit_stops_and_clears_unit(self):
        # {"責務":{"test_loop_limit_stops_and_clears_unit":"ループ上限を超えたら、続けさせずに単位を解除して止めることを確かめる"}}
        root = self.repo(gate_exit=2)
        state = unit_dir(root)
        (state / "active").touch()
        (state / "loops").write_text("60")
        self.assertEqual(run_stop(root), "")
        self.assertFalse((state / "active").exists())


if __name__ == "__main__":
    unittest.main()
