import unittest

from neo_data_dup_check import neo_data_dup_check


class NeoDataDupCheckTest(unittest.TestCase):
    # 正常系: 重複率が上限以下なら ok、超えたら「重複が多い」
    def test_ok_and_problem(self):
        self.assertEqual(neo_data_dup_check(0.05, 0.1), {"ok": True, "problems": []})
        self.assertEqual(neo_data_dup_check(0.5, 0.1), {"ok": False, "problems": ["重複が多い"]})

    # 境界: 重複率が上限と等しければ ok、範囲端の 0 と 1 も受け付ける
    def test_boundary(self):
        self.assertEqual(neo_data_dup_check(0.1, 0.1), {"ok": True, "problems": []})
        self.assertEqual(neo_data_dup_check(0.0, 0.0), {"ok": True, "problems": []})
        self.assertEqual(neo_data_dup_check(1.0, 1.0), {"ok": True, "problems": []})
        self.assertFalse(neo_data_dup_check(1.0, 0.99)["ok"])

    # 型エラー: int・bool・文字列は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_dup_check(0, 0.1)
        with self.assertRaises(TypeError):
            neo_data_dup_check(0.1, True)
        with self.assertRaises(TypeError):
            neo_data_dup_check("0.1", 0.1)

    # 範囲外: 0 未満・1 超過・NaN は ValueError
    def test_value_error(self):
        with self.assertRaises(ValueError):
            neo_data_dup_check(-0.1, 0.1)
        with self.assertRaises(ValueError):
            neo_data_dup_check(0.1, 1.1)
        with self.assertRaises(ValueError):
            neo_data_dup_check(float("nan"), 0.1)


if __name__ == "__main__":
    unittest.main()
