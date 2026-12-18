import unittest

from neo_export_size_text import neo_export_size_text


class NeoExportSizeTextTest(unittest.TestCase):
    # 正常系: 空きがサイズの 1.5 倍以上かで判定する

    def test_enough_space_when_free_is_one_and_half_times_size(self):
        self.assertEqual(neo_export_size_text(100, 150), "書き出せる")
        self.assertEqual(neo_export_size_text(100, 300), "書き出せる")

    # 範囲境界: 1.5 倍のちょうど下は容量不足

    def test_insufficient_space_just_below_one_and_half_times(self):
        self.assertEqual(neo_export_size_text(100, 149), "容量不足")
        self.assertEqual(neo_export_size_text(0, 0), "書き出せる")

    # 拒否系: 型違いと負の値を確認する

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_export_size_text(True, 10)
        with self.assertRaises(TypeError):
            neo_export_size_text(10, 1.5)

    def test_rejects_negative_values(self):
        with self.assertRaises(ValueError):
            neo_export_size_text(-1, 10)
        with self.assertRaises(ValueError):
            neo_export_size_text(10, -1)


if __name__ == "__main__":
    unittest.main()
