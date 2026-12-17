import unittest

from neo_top_k_check import check_top_k


class CheckTopKTest(unittest.TestCase):
    # 正常系: 範囲内の値と note の文言を確認する

    def test_typical_value_has_narrowing_note(self):
        result = check_top_k(40)
        self.assertEqual(result["ok"], True)
        self.assertEqual(result["problems"], [])
        self.assertEqual(result["note"], "上位 40 件の候補に絞る")

    def test_zero_means_disabled(self):
        result = check_top_k(0)
        self.assertTrue(result["ok"])
        self.assertEqual(result["note"], "無効（全候補を使う）")

    # 境界値: 上限 1000 は含み、1001 は問題にする

    def test_upper_bound_is_ok(self):
        result = check_top_k(1000)
        self.assertTrue(result["ok"])
        self.assertEqual(result["note"], "上位 1000 件の候補に絞る")

    def test_above_upper_bound_is_problem(self):
        result = check_top_k(1001)
        self.assertFalse(result["ok"])
        self.assertIn("1000 以下", result["problems"][0])
        self.assertIn("範囲外", result["note"])

    def test_negative_is_problem(self):
        result = check_top_k(-1)
        self.assertFalse(result["ok"])
        self.assertIn("0 以上", result["problems"][0])

    # 拒否系: bool・float・文字列は TypeError にする

    def test_rejects_bool_float_and_string(self):
        with self.assertRaises(TypeError):
            check_top_k(False)
        with self.assertRaises(TypeError):
            check_top_k(10.0)
        with self.assertRaises(TypeError):
            check_top_k("10")


if __name__ == "__main__":
    unittest.main()
