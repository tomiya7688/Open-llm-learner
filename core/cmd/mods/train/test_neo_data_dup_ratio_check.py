import unittest

from neo_data_dup_ratio_check import neo_data_dup_ratio_check


class NeoDataDupRatioCheckTest(unittest.TestCase):
    # 正常系: 0.2 以下なら ok、超えたら「重複が多い」
    def test_ok_and_problem(self):
        self.assertEqual(neo_data_dup_ratio_check(0.1), {"ok": True, "problems": []})
        self.assertEqual(neo_data_dup_ratio_check(0.5), {"ok": False, "problems": ["重複が多い"]})

    # 境界: 0.2 ちょうどは ok、0.2 を超えると問題。0.0 と 1.0 も受け付ける
    def test_boundary(self):
        self.assertTrue(neo_data_dup_ratio_check(0.2)["ok"])
        self.assertFalse(neo_data_dup_ratio_check(0.2000001)["ok"])
        self.assertTrue(neo_data_dup_ratio_check(0.0)["ok"])
        self.assertFalse(neo_data_dup_ratio_check(1.0)["ok"])

    # 型エラー: int・bool・文字列は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_dup_ratio_check(0)
        with self.assertRaises(TypeError):
            neo_data_dup_ratio_check(True)
        with self.assertRaises(TypeError):
            neo_data_dup_ratio_check("0.1")

    # 範囲外: 負・1.0 超過・NaN は ValueError
    def test_value_error(self):
        with self.assertRaises(ValueError):
            neo_data_dup_ratio_check(-0.1)
        with self.assertRaises(ValueError):
            neo_data_dup_ratio_check(1.5)
        with self.assertRaises(ValueError):
            neo_data_dup_ratio_check(float("nan"))


if __name__ == "__main__":
    unittest.main()
