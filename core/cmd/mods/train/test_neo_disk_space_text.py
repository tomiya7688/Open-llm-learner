import unittest

from neo_disk_space_text import disk_space_text


class DiskSpaceTextTest(unittest.TestCase):
    # 正常系: 単位の選択と小数第1位の表示を確認する

    def test_zero_bytes(self):
        self.assertEqual(disk_space_text(0), "0 B")

    def test_bytes_below_1024_are_integer(self):
        self.assertEqual(disk_space_text(1023), "1023 B")

    def test_exactly_1_kb(self):
        self.assertEqual(disk_space_text(1024), "1.0 KB")

    def test_fractional_kb(self):
        self.assertEqual(disk_space_text(1536), "1.5 KB")

    def test_twelve_point_five_gb(self):
        self.assertEqual(disk_space_text(int(12.5 * 1024**3)), "12.5 GB")

    def test_exactly_1_mb(self):
        self.assertEqual(disk_space_text(1024**2), "1.0 MB")

    def test_promotes_when_rounding_reaches_1024(self):
        self.assertEqual(disk_space_text(1024**2 - 1), "1.0 MB")

    def test_exactly_1_pb(self):
        self.assertEqual(disk_space_text(1024**5), "1.0 PB")

    def test_caps_at_largest_unit(self):
        self.assertEqual(disk_space_text(1024**6), "1024.0 PB")

    # 異常系: 負・型違いを確認する

    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            disk_space_text(-1)

    def test_negative_large_raises_value_error(self):
        with self.assertRaises(ValueError):
            disk_space_text(-1024)

    def test_true_raises_type_error(self):
        with self.assertRaises(TypeError):
            disk_space_text(True)

    def test_false_raises_type_error(self):
        with self.assertRaises(TypeError):
            disk_space_text(False)

    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            disk_space_text(12.5)

    def test_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            disk_space_text("1024")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            disk_space_text(None)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            disk_space_text([1024])


if __name__ == "__main__":
    unittest.main()
