# 短い計測による時間の見積もり（timing.py・U399）の試験。大きい学習は走らせない。
# {"責務":{"module":"estimate_total の計算と注記、measure_step_seconds が正の数を返すこと、time_estimate op が成果物を書かないこと"}}
import os
import tempfile
import unittest

import presets
import timing
import trainer


# {"責務":{"_small_cfg":"size-small の小さい設定（context と batch を縮めて速くする）"},"戻り値":{"cfg":"設定の辞書"}}
def _small_cfg():
    cfg = {"d_model": 16, "n_head": 2, "n_layer": 1, "context": 16, "batch_size": 2, "device": "cpu"}
    preset = next(p for p in presets.PRESETS if p["id"] == "size-small")
    return {**preset.get("settings", {}), **cfg}


class TimingTest(unittest.TestCase):
    # {"責務":{"test_estimate_total_multiplies":"1 ステップ 2 秒・10 ステップで 20 秒を返す"}}
    def test_estimate_total_multiplies(self):
        self.assertEqual(timing.estimate_total(2.0, 10)["total_seconds"], 20.0)

    # {"責務":{"test_estimate_total_has_note":"注記が必ず付き、概算と分かる"}}
    def test_estimate_total_has_note(self):
        for sec, n in ((2.0, 10), (0.0, 1), (0.5, 1000)):
            self.assertIn("概算", timing.estimate_total(sec, n)["note"])

    # {"責務":{"test_measure_returns_positive":"size-small の小さい設定で、steps=2 の計測が正の数を返す"}}
    def test_measure_returns_positive(self):
        sec = timing.measure_step_seconds(_small_cfg(), steps=2)
        self.assertGreater(sec, 0)

    # {"責務":{"test_time_estimate_op_writes_nothing":"time_estimate op は結果を返し、一時フォルダの中身を増やさない"}}
    def test_time_estimate_op_writes_nothing(self):
        self.assertIn("time_estimate", trainer.OPS)
        with tempfile.TemporaryDirectory() as tmp:
            before = os.listdir(tmp)
            res = trainer.OPS["time_estimate"](dict(_small_cfg(), total_steps=10, measure_steps=2,
                                                    out_dir=os.path.join(tmp, "out")))
            self.assertEqual(os.listdir(tmp), before)
        self.assertEqual(set(res), {"seconds_per_step", "total_seconds", "note", "hardware", "measured_steps"})
        self.assertAlmostEqual(res["total_seconds"], res["seconds_per_step"] * 10)
        self.assertIn("概算", res["note"])


if __name__ == "__main__":
    unittest.main()
