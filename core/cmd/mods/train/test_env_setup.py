# 環境導入の op（U561）の試験。偽のスクリプトで試し、実際の apt・pip は動かさない。
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO

import env_setup


# {"責務":{"_fake":"引数を記録し、数行を出して終わる偽のスクリプトを作る"},"引数":{"d":"置き場","code":"終了コード"},"戻り値":{"path":"スクリプトのパス（記録は d/args.txt）"}}
def _fake(d, code=0):
    path = os.path.join(d, "fake.sh")
    with open(path, "w", encoding="utf-8") as f:
        f.write('echo "ARGS:$*" >> "%s/args.txt"\necho 一行目\necho 二行目\nexit %d\n' % (d, code))
    return path


class EnvSetupTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダを用意する"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = self.tmp.name
        self.addCleanup(self.tmp.cleanup)

    # {"責務":{"calls":"偽のスクリプトの起動の記録を返す"}}
    def calls(self):
        p = os.path.join(self.d, "args.txt")
        if not os.path.exists(p):
            return []
        with open(p, encoding="utf-8") as f:
            return f.read().splitlines()

    # {"責務":{"test_plan_passes_dry_run_and_returns_lines":"計画は --dry-run で起動し、出力を返す"}}
    def test_plan_passes_dry_run_and_returns_lines(self):
        res = env_setup.plan({}, script=_fake(self.d))
        self.assertEqual(self.calls(), ["ARGS:--dry-run"])
        self.assertEqual(res["lines"], ["一行目", "二行目"])
        self.assertEqual(res["exit_code"], 0)

    # {"責務":{"test_plan_never_runs_without_dry_run":"force を付けても計画には常に --dry-run が付く"}}
    def test_plan_never_runs_without_dry_run(self):
        env_setup.plan({"force": True}, script=_fake(self.d))
        self.assertEqual(self.calls(), ["ARGS:--dry-run --force"])

    # {"責務":{"test_run_without_confirm_does_not_start":"確認なし（無し・文字列・1）では起動しない"}}
    def test_run_without_confirm_does_not_start(self):
        script = _fake(self.d)
        for req in ({}, {"confirm": False}, {"confirm": "true"}, {"confirm": 1}):
            with self.assertRaises(env_setup.EnvSetupError):
                env_setup.run(req, script=script)
        self.assertEqual(self.calls(), [])

    # {"責務":{"test_run_streams_events_and_reports_exit":"確認ありなら --dry-run なしで起動し、EVENT を逐次出す"}}
    def test_run_streams_events_and_reports_exit(self):
        buf = StringIO()
        with redirect_stdout(buf):
            res = env_setup.run({"confirm": True}, script=_fake(self.d, 3))
        self.assertEqual(self.calls(), ["ARGS:"])
        events = [l for l in buf.getvalue().splitlines() if l.startswith("EVENT: ")]
        self.assertEqual(len(events), 2)
        self.assertIn("一行目", events[0])
        self.assertEqual((res["exit_code"], res["ok"], res["line_count"]), (3, False, 2))

    # {"責務":{"test_force_must_be_bool":"force は真偽値だけ。引数の注入を許さない"}}
    def test_force_must_be_bool(self):
        for bad in ("--force; rm -rf /", 1, ["x"]):
            with self.assertRaises(env_setup.EnvSetupError):
                env_setup.plan({"force": bad}, script=_fake(self.d))
        self.assertEqual(self.calls(), [])

    # {"責務":{"test_script_path_is_fixed":"要求の script・path は無視され、固定のスクリプトだけを使う"}}
    def test_script_path_is_fixed(self):
        self.assertTrue(env_setup.SCRIPT.endswith(os.path.join("tools", "setup_train_env.sh")))
        self.assertTrue(os.path.isfile(env_setup.SCRIPT))
        evil = _fake(self.d)
        # 要求に任意のパスを入れても、起動の引数に影響しない（_args_of は force だけを見る）
        self.assertEqual(env_setup._args_of({"script": evil, "path": evil, "force": True}, True), ["--dry-run", "--force"])

    # {"責務":{"test_missing_script_is_rejected":"スクリプトが無ければ拒否する"}}
    def test_missing_script_is_rejected(self):
        with self.assertRaises(env_setup.EnvSetupError):
            env_setup.plan({}, script=os.path.join(self.d, "none.sh"))

    # {"責務":{"test_op_rejects_unknown_mode_and_unconfirmed_run":"op の入口は mode の誤りと確認なしを InputError にする"}}
    def test_op_rejects_unknown_mode_and_unconfirmed_run(self):
        import trainer
        for req in ({}, {"mode": "x"}, {"mode": "run"}, {"mode": "run", "confirm": "yes"}):
            with self.assertRaises(trainer.InputError):
                env_setup.env_setup_op(req)

    # {"責務":{"test_real_script_plan_is_dry":"実在のスクリプトの計画は --dry-run だけで終わる（何も入れない）"}}
    def test_real_script_plan_is_dry(self):
        res = env_setup.plan({})
        self.assertIn(res["exit_code"], (0,))
        self.assertTrue(res["lines"])


if __name__ == "__main__":
    unittest.main()
