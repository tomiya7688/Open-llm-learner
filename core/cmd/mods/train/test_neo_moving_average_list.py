import unittest

from neo_moving_average_list import moving_average_list


class MovingAverageListTest(unittest.TestCase):
    # 正常系: 窓の平均が位置ごとに正しく出ることを確認する

    def test_basic_window(self):
        self.assertEqual(moving_average_list([1, 2, 3, 4], 2), [1.5, 2.5, 3.5])

    def test_mixed_int_and_float(self):
        self.assertEqual(moving_average_list([1, 2.5, 3], 2), [1.75, 2.75])

    # 境界値: 窓幅が 1 と要素数に等しい場合、空リストを確認する

    def test_window_one_returns_floats(self):
        result = moving_average_list([1, 2], 1)
        self.assertEqual(result, [1.0, 2.0])
        self.assertTrue(all(isinstance(x, float) for x in result))

    def test_window_equal_to_length(self):
        self.assertEqual(moving_average_list([1, 2, 3], 3), [2.0])

    def test_empty_list_returns_empty(self):
        self.assertEqual(moving_average_list([], 3), [])

    # 値エラー: 窓幅の範囲外と有限でない要素を確認する

    def test_window_longer_than_list_raises(self):
        with self.assertRaises(ValueError):
            moving_average_list([1, 2], 3)

    def test_window_below_one_raises(self):
        with self.assertRaises(ValueError):
            moving_average_list([1, 2], 0)
        with self.assertRaises(ValueError):
            moving_average_list([1, 2], -1)

    def test_nonfinite_element_raises(self):
        with self.assertRaises(ValueError):
            moving_average_list([1.0, float("nan")], 2)

    # 型違い: list 以外、bool、数値以外の要素を確認する

    def test_wrong_container_and_window_types_raise(self):
        with self.assertRaises(TypeError):
            moving_average_list((1, 2), 2)
        with self.assertRaises(TypeError):
            moving_average_list([1, 2], 2.0)
        with self.assertRaises(TypeError):
            moving_average_list([1, 2], True)

    def test_bool_and_string_elements_raise(self):
        with self.assertRaises(TypeError):
            moving_average_list([True, 1], 2)
        with self.assertRaises(TypeError):
            moving_average_list([1, "2"], 2)


if __name__ == "__main__":
    unittest.main()
