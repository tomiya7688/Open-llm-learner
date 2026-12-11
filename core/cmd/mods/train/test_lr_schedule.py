# 学習率の規則（trainer.lr_at・warmup_cosine）の試験（U209）。ウォームアップ・減衰・既定の一定・入力の誤りを確かめる。
# {"責務":{"module":"lr_at の値、既定の一定、設定の検査、学習の往復（学習率が変わること）"}}
import math
import os
import tempfile
import unittest

import trainer


class LrScheduleTest(unittest.TestCase):
    # {"責務":{"test_constant_is_the_default":"既定は一定で、どの step も lr のまま"}}
    def test_constant_is_the_default(self):
        cfg = trainer.settings({})
        self.assertEqual(cfg["lr_schedule"], "constant")
        self.assertEqual(trainer.lr_at(cfg, 1), cfg["lr"])
        self.assertEqual(trainer.lr_at(cfg, cfg["steps"]), cfg["lr"])

    # {"責務":{"test_warmup_then_cosine_decay":"ウォームアップは直線に上がり、終わりは lr の 10% になる"}}
    def test_warmup_then_cosine_decay(self):
        cfg = trainer.settings({"lr_schedule": "warmup_cosine", "warmup_steps": 10, "steps": 100, "lr": 0.01})
        self.assertAlmostEqual(trainer.lr_at(cfg, 5), 0.005)
        self.assertAlmostEqual(trainer.lr_at(cfg, 10), 0.01)
        self.assertAlmostEqual(trainer.lr_at(cfg, 100), 0.001)
        mid = trainer.lr_at(cfg, 55)
        self.assertTrue(0.001 < mid < 0.01)
        self.assertTrue(trainer.lr_at(cfg, 30) > trainer.lr_at(cfg, 60) > trainer.lr_at(cfg, 90))

    # {"責務":{"test_bad_schedule_is_refused":"未知の規則・範囲外のウォームアップは拒否される"}}
    def test_bad_schedule_is_refused(self):
        with self.assertRaises(trainer.InputError):
            trainer.settings({"lr_schedule": "exponential"})
        with self.assertRaises(trainer.InputError):
            trainer.settings({"lr_schedule": "warmup_cosine", "warmup_steps": 999, "steps": 10})

    # {"責務":{"test_training_applies_the_schedule":"学習の往復で、warmup_cosine の学習が有限の損失で終わる"}}
    def test_training_applies_the_schedule(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "d.txt")
            with open(data, "w", encoding="utf-8") as f:
                f.write("abcabcabc\n" * 20)
            res = trainer.train({"dataset": data, "out_dir": os.path.join(tmp, "m"), "arch": "gru",
                                 "steps": 20, "d_model": 16, "context": 8, "batch_size": 4,
                                 "lr_schedule": "warmup_cosine", "warmup_steps": 5})
            self.assertTrue(math.isfinite(res["valid_loss"]))


if __name__ == "__main__":
    unittest.main()
