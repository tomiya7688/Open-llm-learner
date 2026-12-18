import unittest

from neo_gpu_share_check import neo_gpu_share_check


class GpuShareCheckTest(unittest.TestCase):
    # 正常系: 範囲内の値は ok になる

    def test_accepts_value_in_range(self):
        self.assertEqual(neo_gpu_share_check(0.5), {"ok": True, "problems": []})

    # 範囲境界: 0.1 と 1.0 は含み、その外側は問題にする

    def test_accepts_boundaries(self):
        self.assertTrue(neo_gpu_share_check(0.1)["ok"])
        self.assertTrue(neo_gpu_share_check(1.0)["ok"])

    def test_reports_out_of_range(self):
        for value in (0.09, 1.01, float("nan")):
            result = neo_gpu_share_check(value)
            self.assertFalse(result["ok"])
            self.assertEqual(result["problems"], ["GPU 使用率の上限が範囲外"])

    # 型エラー: bool と文字列などを拒否する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_gpu_share_check(True)
        with self.assertRaises(TypeError):
            neo_gpu_share_check("0.5")
        with self.assertRaises(TypeError):
            neo_gpu_share_check(None)


if __name__ == "__main__":
    unittest.main()
