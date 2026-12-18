import unittest

from neo_data_long_row_check import neo_data_long_row_check


class NeoDataLongRowCheckTest(unittest.TestCase):
    # 正常系: 長い行の数が上限以下なら ok、超えたら「長すぎる行が多い」
    def test_ok_and_problem(self):
        self.assertEqual(neo_data_long_row_check(2, 5), {"ok": True, "problems": []})
        self.assertEqual(neo_data_long_row_check(6, 5), {"ok": False, "problems": ["長すぎる行が多い"]})

    # 境界: 上限と同数は ok、上限+1 は問題、0 同士は ok
    def test_boundary(self):
        self.assertTrue(neo_data_long_row_check(5, 5)["ok"])
        self.assertFalse(neo_data_long_row_check(6, 5)["ok"])
        self.assertTrue(neo_data_long_row_check(0, 0)["ok"])

    # 型エラー: bool・float・文字列は TypeError（long_count と limit の両方）
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_long_row_check(True, 5)
        with self.assertRaises(TypeError):
            neo_data_long_row_check(1, 5.0)
        with self.assertRaises(TypeError):
            neo_data_long_row_check(1, "5")

    # 範囲外: 負の数は ValueError
    def test_value_error(self):
        with self.assertRaises(ValueError):
            neo_data_long_row_check(-1, 5)
        with self.assertRaises(ValueError):
            neo_data_long_row_check(1, -5)


if __name__ == "__main__":
    unittest.main()
