# run_cycle が importance.plan_allocation と consolidate を使うことの試験（U586）。ネットワークも GPU も使わない。
# {"責務":{"WiringTest":"run_cycle の再配分の予算と統合学習の接続"}}
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import importance  # noqa: E402
import recycle  # noqa: E402
import trainer  # noqa: E402

BASE = {"arch": "transformer", "d_model": 32, "n_layer": 1, "n_head": 2, "context": 8,
        "batch_size": 4, "lr": 0.01, "seed": 0, "device": "cpu", "steps": 3}


class WiringTest(unittest.TestCase):
    # {"責務":{"setUp":"一時フォルダに旧データと新データ、正本を作る"}}
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.old = self.root / "old.txt"
        self.old.write_text("the cat sat on the mat. " * 40, encoding="utf-8")
        self.new = self.root / "new.txt"
        self.new.write_text("a dog ran in the park. " * 40, encoding="utf-8")
        self.src = self.root / "src"
        trainer.train({**BASE, "dataset": str(self.old), "out_dir": str(self.src)})

    def tearDown(self):
        self._tmp.cleanup()

    def _req(self, name, **kw):
        return {"model_dir": str(self.src), "out_dir": str(self.root / name), "dataset": str(self.old),
                "new_dataset": str(self.new), "ratio": 0.5, "focus_steps": 2,
                "max_regression": 100.0, "min_gain": -100.0, **kw}

    # {"責務":{"test_budget_limits_reinit":"plan_allocation が呼ばれ、budget が再配分の数を決める"}}
    def test_budget_limits_reinit(self):
        with mock.patch.object(importance, "plan_allocation", wraps=importance.plan_allocation) as spy:
            full = recycle.run_cycle(self._req("full"))
            one = recycle.run_cycle(self._req("one", budget=1))
        self.assertEqual(spy.call_count, 2)
        self.assertGreater(full["reinit_channels"], 1)
        self.assertEqual(one["reinit_channels"], 1)

    # {"責務":{"test_consolidate_feeds_decision":"consolidate が呼ばれて損失が判定に使われ、0 なら呼ばれない"}}
    def test_consolidate_feeds_decision(self):
        fake = {"old_loss": 1.5, "new_loss": 2.5, "steps": 3}
        with mock.patch.object(recycle, "consolidate", return_value=fake) as cons:
            res = recycle.run_cycle(self._req("c", consolidate_steps=3))
        self.assertEqual(cons.call_count, 1)
        self.assertEqual(cons.call_args.args[6], 3)
        self.assertEqual((res["old_after"], res["new_after"]), (1.5, 2.5))
        with mock.patch.object(recycle, "consolidate") as cons0:
            recycle.run_cycle(self._req("z", consolidate_steps=0))
        cons0.assert_not_called()

    # {"責務":{"test_rejects_bad_consolidate_steps":"不正な consolidate_steps と budget を拒否する"}}
    def test_rejects_bad_consolidate_steps(self):
        for bad in (-1, True, 1.5, recycle.FOCUS_MAX_STEPS + 1):
            with self.assertRaises(ValueError):
                recycle.run_cycle(self._req("x", consolidate_steps=bad))
        with self.assertRaises(ValueError):
            recycle.run_cycle(self._req("y", budget=-1))
        self.assertFalse((self.root / "y").exists())


if __name__ == "__main__":
    unittest.main()
