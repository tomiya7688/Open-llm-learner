import unittest

from neo_data_split_ratio_check import neo_data_split_ratio_check


class NeoDataSplitRatioCheckTest(unittest.TestCase):
    # 正常系: 0.0 より大きく 1.0 未満の値は ok
    def test_ok(self):
        for ratio in [0.5, 0.8, 0.001, 0.999]:
            self.assertEqual(neo_data_split_ratio_check(ratio), {"ok": True, "problems": []})

    # 境界: 0.0 と 1.0 ちょうど、範囲外の値、NaN は problems に入る
    def test_boundary_and_out_of_range(self):
        for bad in [0.0, 1.0, -0.1, 1.5, float("nan")]:
            result = neo_data_split_ratio_check(bad)
            self.assertFalse(result["ok"])
            self.assertEqual(len(result["problems"]), 1)

    # 型エラー: int・bool・str は TypeError（float のみ受け付ける）
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_split_ratio_check(0)
        with self.assertRaises(TypeError):
            neo_data_split_ratio_check(True)
        with self.assertRaises(TypeError):
            neo_data_split_ratio_check("0.8")


if __name__ == "__main__":
    unittest.main()
