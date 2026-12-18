import unittest

from neo_data_empty_check import neo_data_empty_check


class NeoDataEmptyCheckTest(unittest.TestCase):
    # 正常系: 空の行が 0 なら ok、1 以上なら「空の行がある」
    def test_ok_and_problem(self):
        self.assertEqual(neo_data_empty_check(0), {"ok": True, "problems": []})
        self.assertEqual(neo_data_empty_check(3), {"ok": False, "problems": ["空の行がある"]})

    # 境界: 0 と 1 の切り替わり、大きな値
    def test_boundary(self):
        self.assertTrue(neo_data_empty_check(0)["ok"])
        self.assertFalse(neo_data_empty_check(1)["ok"])
        self.assertFalse(neo_data_empty_check(10**9)["ok"])

    # 型エラー: bool・float・文字列は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_data_empty_check(False)
        with self.assertRaises(TypeError):
            neo_data_empty_check(1.0)
        with self.assertRaises(TypeError):
            neo_data_empty_check("0")

    # 範囲外: 負の行数は ValueError
    def test_value_error(self):
        with self.assertRaises(ValueError):
            neo_data_empty_check(-1)


if __name__ == "__main__":
    unittest.main()
