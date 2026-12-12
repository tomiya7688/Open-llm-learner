#!/usr/bin/env python3
# 学習画面の自動調整（U570）の試験。時間枠・機器の判定から候補と試行の上限が決まること、取れない時の戻しを確かめる。
# {"責務":{"AutoTuneTest":"plan の純粋な規則と、auto_tune_op が lr_search を上限内で呼ぶことを確かめる"},
#  "処理":["候補・反復数・段階数の決まり方を見る","機器・時間が取れない時の既定への戻しを見る","小さなデータで op を実行する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auto_tune  # noqa: E402
import trainer  # noqa: E402
import tune  # noqa: E402

SMALL = {"type": "B"}
BASE = {"arch": "transformer", "d_model": 16, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "seed": 0, "device": "cpu"}


class PlanTest(unittest.TestCase):
    # {"責務":{"PlanTest":"plan の規則の試験"},"引数":[],"戻り値":[]}

    def test_small_type_gets_three_candidates_and_large_gets_four(self):
        self.assertEqual(auto_tune.plan(SMALL, 0.01, 600)["lrs"], auto_tune.SMALL_LRS)
        self.assertEqual(auto_tune.plan({"type": "A"}, 0.01, 600)["lrs"], auto_tune.LARGE_LRS)

    def test_estimate_stays_within_the_budget(self):
        for sec in (0.001, 0.05, 0.5):
            for budget in (30, 120, 3600):
                p = auto_tune.plan(SMALL, sec, budget)
                if p["feasible"]:
                    self.assertLessEqual(p["estimated_seconds"], budget * auto_tune.SAFETY + 1e-9)
                    self.assertLessEqual(p["steps"], tune.MAX_STEPS)

    def test_shorter_budget_means_fewer_steps(self):
        a = auto_tune.plan(SMALL, 0.5, 60)
        b = auto_tune.plan(SMALL, 0.5, 600)
        self.assertLess(a["steps"], b["steps"])

    def test_tight_budget_drops_candidates_then_refuses(self):
        p = auto_tune.plan(SMALL, 1.0, 30)  # 1 試行 10 反復 + 余りで 3 候補は入らない
        self.assertTrue(p["feasible"])
        self.assertLess(len(p["lrs"]), 3)
        self.assertTrue(any("減らしました" in n for n in p["notes"]))
        q = auto_tune.plan(SMALL, 5.0, 10)
        self.assertFalse(q["feasible"])
        self.assertEqual(q["lrs"], [])

    def test_missing_profile_falls_back_with_a_note(self):
        p = auto_tune.plan(None, 0.01, 600)
        self.assertTrue(p["fallback"])
        self.assertEqual(p["lrs"], auto_tune.SMALL_LRS)
        self.assertTrue(any("機器の情報" in n for n in p["notes"]))

    def test_missing_timing_uses_small_steps_and_says_so(self):
        p = auto_tune.plan(SMALL, None, 600)
        self.assertTrue(p["fallback"])
        self.assertEqual(p["steps"], auto_tune.FALLBACK_STEPS)
        self.assertIsNone(p["estimated_seconds"])
        self.assertTrue(any("時間を測れなかった" in n for n in p["notes"]))

    def test_trial_cost_matches_lr_search_rungs(self):
        total, trials = auto_tune.trial_cost(3, 40, 2)
        self.assertEqual((total, trials), (3 * 20 + 2 * 40, 5))


class AutoTuneOpTest(unittest.TestCase):
    # {"責務":{"AutoTuneOpTest":"op が lr_search を計画どおりに呼び、理由を日本語で返すことの試験"},"引数":[],"戻り値":[]}

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = self.root / "d.txt"
        self.data.write_text("the cat sat on the mat. " * 40, encoding="utf-8")

    def tearDown(self):
        self._tmp.cleanup()

    def _req(self, **kw):
        return {**BASE, "dataset": str(self.data), "out_dir": str(self.root / "auto"), "steps": 20, **kw}

    def test_op_runs_lr_search_within_plan(self):
        res = auto_tune.auto_tune_op(self._req(budget_seconds=120))
        self.assertIn(res["best_lr"], res["candidates"])
        self.assertEqual(len(res["table"]), len(res["candidates"]))
        self.assertLessEqual(res["steps"], 20)
        self.assertIn("最良の学習率", res["reason"])
        self.assertIn("時間枠", res["reason"])

    def test_op_passes_the_planned_limits_to_lr_search(self):
        fake = {"table": [], "best_lr": 0.003, "best_dir": "x"}
        with mock.patch.object(tune, "lr_search", return_value=fake) as m, \
             mock.patch("timing.measure_step_seconds", return_value=0.01):
            auto_tune.auto_tune_op(self._req(lrs=[0.5], rungs=4, budget_seconds=60))
        sent = m.call_args[0][0]
        self.assertNotIn(0.5, sent["lrs"])  # 利用者の lrs は無視して決め直す
        self.assertLessEqual(sent["steps"], 20)
        self.assertNotIn("budget_seconds", sent)

    def test_op_falls_back_when_hardware_and_timing_fail(self):
        fake = {"table": [], "best_lr": 0.003, "best_dir": "x"}
        with mock.patch.object(tune, "lr_search", return_value=fake) as m, \
             mock.patch("timing.measure_step_seconds", side_effect=RuntimeError("x")), \
             mock.patch("user_profile.profile_defaults", side_effect=RuntimeError("y")):
            res = auto_tune.auto_tune_op(self._req())
        self.assertTrue(res["fallback"])
        self.assertEqual(m.call_args[0][0]["lrs"], auto_tune.SMALL_LRS)
        self.assertGreaterEqual(len(res["notes"]), 2)

    def test_op_refuses_bad_budget_and_too_short_budget(self):
        for b in (0, 5, True, "10", 10 ** 6):
            with self.subTest(b=b), self.assertRaises(trainer.InputError):
                auto_tune.auto_tune_op(self._req(budget_seconds=b))
        with mock.patch("timing.measure_step_seconds", return_value=60.0), self.assertRaises(trainer.InputError):
            auto_tune.auto_tune_op(self._req(budget_seconds=20))

    def test_op_saves_nothing_about_resources(self):
        auto_tune.auto_tune_op(self._req(budget_seconds=120))
        names = {p.name for p in (self.root / "auto").rglob("*") if p.is_file()}
        self.assertFalse(any("profile" in n or "resource" in n for n in names))


if __name__ == "__main__":
    unittest.main()
