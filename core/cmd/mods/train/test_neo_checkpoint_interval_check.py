import unittest

from neo_checkpoint_interval_check import neo_checkpoint_interval_check


class NeoCheckpointIntervalCheckTest(unittest.TestCase):
    # 正常系: 間隔が総ステップ以下なら ok
    def test_ok_when_interval_within_total(self):
        self.assertEqual(neo_checkpoint_interval_check(100, 1000), {"ok": True, "problems": []})

    # 境界: 間隔と総ステップが同じなら ok
    def test_ok_when_interval_equals_total(self):
        self.assertTrue(neo_checkpoint_interval_check(50, 50)["ok"])

    # 境界: 間隔が総ステップより 1 大きいと問題
    def test_problem_when_interval_exceeds_total(self):
        self.assertEqual(
            neo_checkpoint_interval_check(51, 50),
            {"ok": False, "problems": ["保存間隔が長すぎる"]},
        )

    # 境界: 最小値 1 は受け付ける
    def test_minimum_values(self):
        self.assertTrue(neo_checkpoint_interval_check(1, 1)["ok"])

    # 型エラー: bool は int として扱わない
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_checkpoint_interval_check(True, 10)
        with self.assertRaises(TypeError):
            neo_checkpoint_interval_check(1, False)

    # 型エラー: float や str は TypeError
    def test_non_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_checkpoint_interval_check(1.0, 10)
        with self.assertRaises(TypeError):
            neo_checkpoint_interval_check(1, "10")

    # 範囲外: 0 以下は ValueError
    def test_out_of_range_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_checkpoint_interval_check(0, 10)
        with self.assertRaises(ValueError):
            neo_checkpoint_interval_check(1, 0)


if __name__ == "__main__":
    unittest.main()
