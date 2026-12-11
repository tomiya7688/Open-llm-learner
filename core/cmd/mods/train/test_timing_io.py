# 時間の見積もりの読込・保存の項（timing.estimate_total の load_seconds・save_seconds）の試験。学習は走らせない。
# {"責務":{"module":"読込と保存の項が合計に入ること、与えられない項が「未測定」と返ること、負の値の拒否"}}
import unittest

import timing
import trainer


class TimingIoTest(unittest.TestCase):
    # {"責務":{"test_load_and_save_are_added_to_total":"読込 3 秒・保存 1.5 秒を渡すと、学習の 20 秒と合わせて 24.5 秒になる"}}
    def test_load_and_save_are_added_to_total(self):
        res = timing.estimate_total(2.0, 10, load_seconds=3.0, save_seconds=1.5)
        self.assertEqual(res["load_seconds"], 3.0)
        self.assertEqual(res["save_seconds"], 1.5)
        self.assertAlmostEqual(res["total_seconds"], 24.5)
        self.assertEqual(res["unmeasured"], [])

    # {"責務":{"test_missing_load_or_save_is_unmeasured":"読込だけ渡すと保存は「未測定」で、合計には保存が入らない"}}
    def test_missing_load_or_save_is_unmeasured(self):
        res = timing.estimate_total(2.0, 10, load_seconds=3.0)
        self.assertEqual(res["save_seconds"], "未測定")
        self.assertEqual(res["unmeasured"], ["save_seconds"])
        self.assertAlmostEqual(res["total_seconds"], 23.0)
        self.assertIn("未測定", res["note"])

    # {"責務":{"test_no_io_given_returns_unmeasured":"読込・保存を渡さない時は両方とも「未測定」と返し、既定の秒数を作らない"}}
    def test_no_io_given_returns_unmeasured(self):
        res = timing.estimate_total(2.0, 10)
        self.assertEqual(res["load_seconds"], "未測定")
        self.assertEqual(res["save_seconds"], "未測定")
        self.assertEqual(res["unmeasured"], ["load_seconds", "save_seconds"])
        self.assertEqual(res["total_seconds"], 20.0)
        self.assertIn("概算", res["note"])

    # {"責務":{"test_zero_io_is_measured_not_unmeasured":"0 秒と測れた値は「未測定」にせず、合計に 0 として入る"}}
    def test_zero_io_is_measured_not_unmeasured(self):
        res = timing.estimate_total(2.0, 10, load_seconds=0, save_seconds=0)
        self.assertEqual(res["load_seconds"], 0.0)
        self.assertEqual(res["unmeasured"], [])
        self.assertEqual(res["total_seconds"], 20.0)

    # {"責務":{"test_negative_io_is_rejected":"読込・保存が負の値なら InputError で拒否する"}}
    def test_negative_io_is_rejected(self):
        with self.assertRaisesRegex(trainer.InputError, "load_seconds"):
            timing.estimate_total(2.0, 10, load_seconds=-1.0)
        with self.assertRaisesRegex(trainer.InputError, "save_seconds"):
            timing.estimate_total(2.0, 10, save_seconds=-0.5)


if __name__ == "__main__":
    unittest.main()
