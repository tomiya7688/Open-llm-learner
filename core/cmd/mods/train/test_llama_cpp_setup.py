# llama.cpp 導入の op（U621）の試験。subprocess は差し替え、実際の clone・build はしない。
import subprocess
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest import mock

import llama_cpp_setup as m
import trainer


class LlamaCppSetupTest(unittest.TestCase):
    # {"責務":{"test_plan_returns_argv_without_subprocess":"plan が argv と版を返し、起動しないことを確かめる"}}
    def test_plan_returns_argv_without_subprocess(self):
        with mock.patch.object(subprocess, "run") as r, mock.patch.object(subprocess, "Popen") as p:
            res = m.llama_cpp_setup_op({"op": "llama_cpp_setup", "mode": "plan"})
        r.assert_not_called()
        p.assert_not_called()
        self.assertEqual(res["revision"], m.PINNED_REVISION)
        self.assertEqual(res["commands"], m.commands())
        self.assertEqual(res["commands"][0][:5], ["git", "clone", "--depth", "1", "--no-checkout"])
        self.assertIn(m.PINNED_REVISION, res["commands"][1])
        self.assertIn("-DLLAMA_CURL=OFF", res["commands"][3])
        self.assertEqual(res["commands"][4][-3:], ["llama-cli", "llama-tokenize", "llama-perplexity"])

    # {"責務":{"test_run_without_confirm_is_refused":"confirm が true でなければ拒否し、起動しないことを確かめる"}}
    def test_run_without_confirm_is_refused(self):
        for bad in ({"mode": "run"}, {"mode": "run", "confirm": "true"}, {"mode": "run", "confirm": 1}, {"mode": "run", "confirm": False}):
            with mock.patch.object(subprocess, "run") as r:
                with self.assertRaises(trainer.InputError):
                    m.llama_cpp_setup_op(bad)
            r.assert_not_called()

    # {"責務":{"test_run_with_confirm_calls_fixed_argv_in_order":"confirm が true なら固定の argv を順に起動し、EVENT を出すことを確かめる"}}
    def test_run_with_confirm_calls_fixed_argv_in_order(self):
        calls = []

        def fake(argv, **kw):
            calls.append(argv)
            return subprocess.CompletedProcess(argv, 0)

        out = StringIO()
        with mock.patch.object(subprocess, "run", side_effect=fake), redirect_stdout(out):
            res = m.llama_cpp_setup_op({"mode": "run", "confirm": True})
        self.assertEqual(calls, m.commands())
        self.assertTrue(res["ok"])
        self.assertEqual(res["steps"], len(m.commands()))
        self.assertEqual(out.getvalue().count("EVENT: "), 2 * len(calls))

    # {"責務":{"test_run_stops_on_failure":"途中で失敗したら以降を起動しないことを確かめる"}}
    def test_run_stops_on_failure(self):
        calls = []

        def fake(argv, **kw):
            calls.append(argv)
            return subprocess.CompletedProcess(argv, 1 if len(calls) == 2 else 0)

        with mock.patch.object(subprocess, "run", side_effect=fake), redirect_stdout(StringIO()):
            res = m.run({"mode": "run", "confirm": True})
        self.assertEqual(len(calls), 2)
        self.assertFalse(res["ok"])
        self.assertEqual(res["steps"], 1)

    # {"責務":{"test_bad_requests_are_refused":"辞書でない・空・未知の mode・余計な項目を拒否することを確かめる"}}
    def test_bad_requests_are_refused(self):
        for bad in ([], "plan", None, {}, {"mode": "other"}, {"mode": "plan", "url": "http://x"}, {"mode": "run", "confirm": True, "dir": "/"}):
            with mock.patch.object(subprocess, "run") as r:
                with self.assertRaises(trainer.InputError):
                    m.llama_cpp_setup_op(bad)
            r.assert_not_called()


if __name__ == "__main__":
    unittest.main()
