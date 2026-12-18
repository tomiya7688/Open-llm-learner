# 判断: 純粋関数の試験。副作用なし。

import unittest

from neo_data_label_count_check import neo_data_label_count_check


class TestNeoDataLabelCountCheck(unittest.TestCase):
    # 境界: 0 と 1000 は ok
    def test_bounds_are_ok(self):
        self.assertEqual(neo_data_label_count_check(0), {"ok": True, "problems": []})
        self.assertEqual(neo_data_label_count_check(1000), {"ok": True, "problems": []})

    # 境界: 1001 は問題になる
    def test_over_limit_is_problem(self):
        self.assertEqual(
            neo_data_label_count_check(1001),
            {"ok": False, "problems": ["ラベルの種類が多すぎる"]},
        )

    # 範囲外: 負の値は ValueError
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_data_label_count_check(-1)

    # 型エラー: int 以外（bool を含む）は TypeError
    def test_non_int_raises_type_error(self):
        for bad in (True, 1.0, "5", None):
            with self.assertRaises(TypeError):
                neo_data_label_count_check(bad)


if __name__ == "__main__":
    unittest.main()
