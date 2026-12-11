#!/usr/bin/env python3
# 学習率の規則 linear と step の値・境界・入力の誤りを確かめる試験（U343）。ウォームアップ中・減衰の境界・最後の step を数値で見る。
# {"責務":{"module":"linear と step の学習率の値、既定の間隔、入力の検査（不正な名前・不正な step_size・gamma）"}}
import unittest

import trainer


class LrScheduleRulesTest(unittest.TestCase):
    # {"責務":{"test_linear_warmup_and_decay_to_zero":"linear はウォームアップの後、最後の step で 0 に向かって直線に減る"}}
    def test_linear_warmup_and_decay_to_zero(self):
        cfg = trainer.settings({"lr_schedule": "linear", "warmup_steps": 10, "steps": 100, "lr": 0.01})
        # ウォームアップ中は直線に上がる
        self.assertAlmostEqual(trainer.lr_at(cfg, 1), 0.001)
        self.assertAlmostEqual(trainer.lr_at(cfg, 5), 0.005)
        # ウォームアップの終わりは lr
        self.assertAlmostEqual(trainer.lr_at(cfg, 10), 0.01)
        # 減衰の中央（step 55 は 90 step のちょうど半分）
        self.assertAlmostEqual(trainer.lr_at(cfg, 55), 0.005)
        # 最後の step で 0
        self.assertAlmostEqual(trainer.lr_at(cfg, 100), 0.0)

    # {"責務":{"test_linear_without_warmup_decays_from_first_step":"ウォームアップが 0 なら linear は 1 step 目から直線に減り、最後の step で 0 になる"}}
    def test_linear_without_warmup_decays_from_first_step(self):
        cfg = trainer.settings({"lr_schedule": "linear", "steps": 4, "lr": 0.08})
        self.assertAlmostEqual(trainer.lr_at(cfg, 1), 0.06)
        self.assertAlmostEqual(trainer.lr_at(cfg, 2), 0.04)
        self.assertAlmostEqual(trainer.lr_at(cfg, 3), 0.02)
        self.assertAlmostEqual(trainer.lr_at(cfg, 4), 0.0)

    # {"責務":{"test_step_default_interval_is_one_third":"step の既定の間隔は steps の 1/3 で、境界ごとに gamma 倍になる"}}
    def test_step_default_interval_is_one_third(self):
        # steps 9 なので間隔は 3。step 3 までは lr、step 4 から 1 回目の減衰
        cfg = trainer.settings({"lr_schedule": "step", "steps": 9, "lr": 0.01})
        self.assertIsNone(cfg["step_size"])
        self.assertAlmostEqual(trainer.lr_at(cfg, 1), 0.01)
        self.assertAlmostEqual(trainer.lr_at(cfg, 3), 0.01)
        self.assertAlmostEqual(trainer.lr_at(cfg, 4), 0.005)
        self.assertAlmostEqual(trainer.lr_at(cfg, 6), 0.005)
        self.assertAlmostEqual(trainer.lr_at(cfg, 7), 0.0025)
        self.assertAlmostEqual(trainer.lr_at(cfg, 9), 0.0025)

    # {"責務":{"test_step_explicit_size_and_gamma":"step_size と gamma を指定すると、その間隔と倍率で下がる"}}
    def test_step_explicit_size_and_gamma(self):
        cfg = trainer.settings({"lr_schedule": "step", "steps": 20, "lr": 0.1, "step_size": 5, "gamma": 0.1})
        self.assertAlmostEqual(trainer.lr_at(cfg, 5), 0.1)
        self.assertAlmostEqual(trainer.lr_at(cfg, 6), 0.01)
        self.assertAlmostEqual(trainer.lr_at(cfg, 11), 0.001)
        self.assertAlmostEqual(trainer.lr_at(cfg, 20), 0.0001)

    # {"責務":{"test_step_default_interval_never_below_one":"steps が 1 や 2 のときも既定の間隔は 1 以上になる"}}
    def test_step_default_interval_never_below_one(self):
        cfg = trainer.settings({"lr_schedule": "step", "steps": 2, "lr": 0.01})
        self.assertAlmostEqual(trainer.lr_at(cfg, 1), 0.01)
        self.assertAlmostEqual(trainer.lr_at(cfg, 2), 0.005)

    # {"責務":{"test_unknown_name_is_refused":"不正な規則名は、新しい名前を含めて InputError で拒否される"}}
    def test_unknown_name_is_refused(self):
        for name in ("exp", "Linear", "cosine", ""):
            with self.subTest(name=name):
                with self.assertRaises(trainer.InputError):
                    trainer.settings({"lr_schedule": name})

    # {"責務":{"test_bad_step_size_is_refused":"step_size が 0 以下・小数・真偽値なら InputError で拒否される"}}
    def test_bad_step_size_is_refused(self):
        for bad in (0, -1, 1.5, True):
            with self.subTest(step_size=bad):
                with self.assertRaises(trainer.InputError):
                    trainer.settings({"lr_schedule": "step", "step_size": bad})

    # {"責務":{"test_bad_gamma_is_refused":"gamma が 0 以下・1 より大きい・数でないなら InputError で拒否される"}}
    def test_bad_gamma_is_refused(self):
        for bad in (0, -0.5, 1.5, "0.5"):
            with self.subTest(gamma=bad):
                with self.assertRaises(trainer.InputError):
                    trainer.settings({"lr_schedule": "step", "gamma": bad})


if __name__ == "__main__":
    unittest.main()
