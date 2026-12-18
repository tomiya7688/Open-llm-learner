import unittest

from neo_storage_warn_label import neo_storage_warn_label


class TestNeoStorageWarnLabel(unittest.TestCase):
    # 正常系: 必要量の 2 倍以上は「余裕あり」（境界を含む）
    def test_plenty(self):
        self.assertEqual(neo_storage_warn_label(200, 100), "余裕あり")
        self.assertEqual(neo_storage_warn_label(500, 100), "余裕あり")

    # 正常系: 1 倍以上 2 倍未満は「ぎりぎり」（1 倍の境界を含む）
    def test_tight(self):
        self.assertEqual(neo_storage_warn_label(100, 100), "ぎりぎり")
        self.assertEqual(neo_storage_warn_label(199, 100), "ぎりぎり")

    # 正常系: 1 倍未満は「不足」
    def test_short(self):
        self.assertEqual(neo_storage_warn_label(99, 100), "不足")

    # 正常系: 必要量 0 は常に「余裕あり」
    def test_zero_need(self):
        self.assertEqual(neo_storage_warn_label(0, 0), "余裕あり")

    # 異常系: bool と非整数は TypeError
    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_storage_warn_label(True, 1)
        with self.assertRaises(TypeError):
            neo_storage_warn_label(1, 1.0)

    # 異常系: 負の値は ValueError
    def test_negative_error(self):
        with self.assertRaises(ValueError):
            neo_storage_warn_label(-1, 0)
        with self.assertRaises(ValueError):
            neo_storage_warn_label(0, -1)


if __name__ == "__main__":
    unittest.main()
