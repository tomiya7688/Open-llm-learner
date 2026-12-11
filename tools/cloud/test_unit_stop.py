#!/usr/bin/env python3
# 停止フック（unit_stop.py）の判定を、一時的な git リポジトリで確かめる試験。
# {"責務":{"UnitStopTest":"停止フックが、単位の状態とゲートの結果に応じて止めるか続けさせるかを正しく判定することを確かめる"},
#  "処理":["一時リポジトリに unit_stop.py と偽の unit_gate.sh を置く","状態（active・loops）と偽ゲートの終了コードを変えて実行し、出力と状態を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時ディレクトリだけを書く"}}
import json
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


class UnitStopNoticeOnceTest(unittest.TestCase):
    # {"責務":{"UnitStopNoticeOnceTest":"同じ判定の通知は一度だけ出し、判定が変わった時と背景待ちの印の時の挙動を確かめる"},
    #  "処理":["一時リポジトリに最小の初回コミットを作り、偽のゲートの出力を一時ファイルから読ませる","単位の印を作って停止フックを複数回実行し、標準出力を見る"]}

    def setUp(self):
        # {"責務":{"setUp":"一時リポジトリ（最小のコミット付き）と単位の印を用意し、後始末を登録する"},
        #  "処理":["git init と初回コミットをする","偽のゲートに出力ファイルを読ませる","active の印を作る"]}
        self.root = Path(tempfile.mkdtemp(prefix="unit-stop-notice-test-"))
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self._git("init", "-q")
        self._git("-c", "user.email=t@example.invalid", "-c", "user.name=t",
                  "commit", "-q", "--allow-empty", "-m", "init")
        cloud = self.root / "tools" / "cloud"
        cloud.mkdir(parents=True)
        shutil.copy(STOP, cloud / "unit_stop.py")
        gate = cloud / "unit_gate.sh"
        gate.write_text('#!/usr/bin/env bash\ncat "$(dirname "$0")/gate_out.txt"\nexit 2\n', encoding="utf-8")
        gate.chmod(0o755)
        self.state = self.root / ".git" / "unit"
        self.state.mkdir(parents=True)
        (self.state / "active").write_text("on", encoding="utf-8")

    def _git(self, *args):
        # {"責務":{"_git":"一時リポジトリで git を実行する"},"処理":["cwd を一時リポジトリにして実行し、失敗したら例外にする"],
        #  "引数":{"args":"git に渡す引数"},"戻り値":"なし","副作用":{"ファイル":"一時リポジトリの git 状態を変える"}}
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def set_gate_output(self, text):
        # {"責務":{"set_gate_output":"偽のゲートが返す出力を差し替える"},
        #  "処理":["gate_out.txt に文字列を書く"],"引数":{"text":"ゲートの標準出力"},"戻り値":"なし",
        #  "副作用":{"ファイル":"gate_out.txt を書く"}}
        (self.root / "tools" / "cloud" / "gate_out.txt").write_text(text, encoding="utf-8")

    def run_stop(self):
        # {"責務":{"run_stop":"一時リポジトリで停止フックを一度動かし、標準出力を返す"},
        #  "処理":["cwd を一時リポジトリにして unit_stop.py を実行する","GIT_ 系の環境変数は外して一時リポジトリだけを見る"],
        #  "引数":[],"戻り値":"標準出力（str）","副作用":{"ファイル":"通知の印と回数を一時リポジトリに書く"}}
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        proc = subprocess.run([sys.executable, str(self.root / "tools" / "cloud" / "unit_stop.py")],
                              capture_output=True, text=True, cwd=self.root, env=env)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return proc.stdout

    def test_first_run_blocks_with_json(self):
        # {"責務":{"test_first_run_blocks_with_json":"初回は decision が block の JSON が出ることを確かめる"},
        #  "処理":["未達の出力を設定して一回実行する","標準出力を JSON として読み、decision を見る"],
        #  "引数":[],"戻り値":"なし","副作用":{"ファイル":"一時リポジトリの通知の印を書く"}}
        self.set_gate_output("実測: 10 行 / 下限: 4000 行\n判定: まだ足りません。\n")
        out = self.run_stop()
        self.assertTrue(out.strip(), "初回は何か出るはず")
        self.assertEqual(json.loads(out)["decision"], "block")

    def test_same_output_is_silent_second_time(self):
        # {"責務":{"test_same_output_is_silent_second_time":"同じゲート出力の 2 回目は何も出ないことを確かめる"},
        #  "処理":["同じ出力で 1 回目（block）と 2 回目（無音）を実行する"],
        #  "引数":[],"戻り値":"なし","副作用":{"ファイル":"一時リポジトリの通知の印を書く"}}
        self.set_gate_output("実測: 10 行 / 下限: 4000 行\n判定: まだ足りません。\n")
        self.assertEqual(json.loads(self.run_stop())["decision"], "block")
        self.assertEqual(self.run_stop(), "", "同じ出力の 2 回目は何も出してはいけない")

    def test_changed_output_blocks_again(self):
        # {"責務":{"test_changed_output_blocks_again":"出力が変わった 3 回目は再び block の JSON が出ることを確かめる"},
        #  "処理":["出力 A で 1 回目（block）と 2 回目（無音）を実行する","出力 B に変えて 3 回目を実行する"],
        #  "引数":[],"戻り値":"なし","副作用":{"ファイル":"一時リポジトリの通知の印と回数を書く"}}
        self.set_gate_output("実測: 10 行 / 下限: 4000 行\n判定: まだ足りません。\n")
        self.assertEqual(json.loads(self.run_stop())["decision"], "block")
        self.assertEqual(self.run_stop(), "")
        self.set_gate_output("実測: 2500 行 / 下限: 4000 行\n判定: まだ足りません。\n")
        third = self.run_stop()
        self.assertTrue(third.strip(), "出力が変わったら再び出るはず")
        self.assertEqual(json.loads(third)["decision"], "block")

    def test_background_wait_mark_silences_output(self):
        # {"責務":{"test_background_wait_mark_silences_output":"背景待ちの印があると、出力が新しくても何も出ないことを確かめる"},
        #  "処理":["印（bg_wait）を作る","未達の新しい出力を設定して実行する"],
        #  "引数":[],"戻り値":"なし","副作用":{"ファイル":"一時リポジトリに印を作る"}}
        (self.state / "bg_wait").write_text("on", encoding="utf-8")
        self.set_gate_output("実測: 1 行 / 下限: 4000 行\n判定: まだ足りません。\n")
        self.assertEqual(self.run_stop(), "", "背景待ちの印があれば何も出してはいけない")


if __name__ == "__main__":
    unittest.main()
