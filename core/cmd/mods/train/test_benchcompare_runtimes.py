# Strata と OpenAI 互換を同じ表に並べる（benchcompare.compare_runtimes・U486）の試験。偽のサーバーだけを使う。
# {"責務":{"module":"同じ表に並ぶこと、計測の無い値が 未測定 になること、接続失敗で表が壊れないことを確かめる"}}
import threading
import unittest
from http.server import HTTPServer

import benchcompare
import trainer
from test_benchtable_openai import closed_port, start
from test_strata_timing import FakeStrata


def start_strata(reply):
    # {"責務":{"start_strata":"偽の Strata を起動し、(サーバー, base_url) を返す"}}
    FakeStrata.reply, FakeStrata.delay = reply, 0.0
    srv = HTTPServer(("127.0.0.1", 0), FakeStrata)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


STRATA_CASES = {"cases": [{"text": "great", "expect": "good"}, {"text": "awful", "expect": "bad"}],
                "labels": ["good", "bad"]}


class CompareRuntimesTest(unittest.TestCase):
    def test_both_runtimes_in_one_table(self):
        o, obase = start()
        s, sbase = start_strata("good")
        for x in (o, s):
            self.addCleanup(x.server_close)
            self.addCleanup(x.shutdown)
        res = benchcompare.compare_runtimes({
            "openai": {"base_url": obase, "model": "m", "prompts": ["a"], "expected": ["a!"]},
            "strata": dict(STRATA_CASES, base_url=sbase)})
        by = {r["runtime"]: r for r in res["rows"]}
        self.assertEqual(set(by), {"openai_compat", "strata"})
        self.assertEqual(by["openai_compat"]["loss"], 0.0)
        self.assertEqual(by["strata"]["loss"], 0.5)
        for r in res["rows"]:
            self.assertEqual(set(res["columns"]) - set(r), set())
        self.assertEqual(res["rows"][0]["runtime"], "openai_compat")

    def test_missing_values_are_unmeasured(self):
        o, obase = start()
        self.addCleanup(o.server_close)
        self.addCleanup(o.shutdown)
        res = benchcompare.compare_runtimes({"openai": {"base_url": obase, "model": "m", "prompts": ["a"]}})
        row = res["rows"][0]
        self.assertEqual(row["loss"], "未測定")
        self.assertEqual(row["expected_match_rate"], "未測定")
        self.assertEqual(row["reproducible_rate"], 1.0)

    def test_connection_failure_keeps_table(self):
        o, obase = start()
        self.addCleanup(o.server_close)
        self.addCleanup(o.shutdown)
        res = benchcompare.compare_runtimes({
            "openai": {"base_url": obase, "model": "m", "prompts": ["a"], "expected": ["a!"]},
            "strata": dict(STRATA_CASES, base_url=closed_port(), timeout=1)})
        self.assertEqual([r["runtime"] for r in res["rows"]], ["openai_compat", "strata"])
        down = res["rows"][1]
        self.assertFalse(down["measured"])
        for col in benchcompare.RUNTIME_COLUMNS:
            self.assertEqual(down[col], "未測定")

    def test_input_errors(self):
        with self.assertRaises(trainer.InputError):
            benchcompare.compare_runtimes({})
        with self.assertRaises(trainer.InputError):
            benchcompare.compare_runtimes({"openai": {"base_url": closed_port(), "model": "m", "prompts": []}})

    def test_format_never_invents_values(self):
        row = benchcompare.format_runtime_row({"runtime": "x", "label": "y", "measured": False, "loss": 0.1,
                                               "seconds": float("nan")})
        self.assertEqual(row["loss"], "未測定")
        self.assertEqual(row["seconds"], "未測定")


if __name__ == "__main__":
    unittest.main()
