import unittest

from neo_improve_check import improve_check


class ImproveCheckTest(unittest.TestCase):
    # 正常系: 小さい値が来た時だけ更新と判定されることを確認する

    def test_smaller_value_updates_best(self):
        self.assertEqual(
            improve_check(0.3, 0.5), {"improved": True, "text": "最良を更新"}
        )

    def test_larger_value_does_not_update(self):
        self.assertEqual(
            improve_check(0.7, 0.5), {"improved": False, "text": "最良を更新せず"}
        )

    def test_int_is_accepted(self):
        self.assertTrue(improve_check(0, 1)["improved"])

    # 境界値: 同じ値と 0 の扱いを確認する

    def test_equal_value_does_not_update(self):
        self.assertFalse(improve_check(0.5, 0.5)["improved"])

    def test_zero_is_allowed(self):
        self.assertFalse(improve_check(0.0, 0.0)["improved"])

    # 値エラー: 負の値と有限でない値を確認する

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            improve_check(-0.1, 0.5)
        with self.assertRaises(ValueError):
            improve_check(0.5, -0.1)

    def test_nonfinite_raises_value_error(self):
        with self.assertRaises(ValueError):
            improve_check(float("nan"), 0.5)
        with self.assertRaises(ValueError):
            improve_check(0.5, float("inf"))

    # 型違い: bool と数値以外を確認する

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            improve_check(True, 0.5)
        with self.assertRaises(TypeError):
            improve_check(0.5, False)

    def test_non_number_raises_type_error(self):
        with self.assertRaises(TypeError):
            improve_check("0.1", 0.5)
        with self.assertRaises(TypeError):
            improve_check(0.5, None)


if __name__ == "__main__":
    unittest.main()
