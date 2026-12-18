import unittest

from neo_bytes_mb_text import neo_bytes_mb_text


class NeoBytesMbTextTest(unittest.TestCase):
    # 正常系: MB 換算と小数 1 桁の表示を確認する

    def test_zero_bytes(self):
        self.assertEqual(neo_bytes_mb_text(0), "0.0 MB")

    def test_exactly_one_mb(self):
        self.assertEqual(neo_bytes_mb_text(1048576), "1.0 MB")

    def test_exactly_two_mb(self):
        self.assertEqual(neo_bytes_mb_text(2097152), "2.0 MB")

    def test_one_and_half_mb(self):
        self.assertEqual(neo_bytes_mb_text(1572864), "1.5 MB")

    def test_half_mb(self):
        self.assertEqual(neo_bytes_mb_text(524288), "0.5 MB")

    def test_rounds_half_up(self):
        # 1.25 MB は .5 を切り上げて 1.3 MB になる
        self.assertEqual(neo_bytes_mb_text(1310720), "1.3 MB")

    def test_small_value_rounds_to_zero(self):
        self.assertEqual(neo_bytes_mb_text(1000), "0.0 MB")

    def test_about_ten_point_one_mb(self):
        self.assertEqual(neo_bytes_mb_text(10 * 1048576 + 104858), "10.1 MB")

    # 異常系: 範囲外と型違いを確認する

    def test_rejects_negative(self):
        with self.assertRaises(ValueError):
            neo_bytes_mb_text(-1)

    def test_rejects_large_negative(self):
        with self.assertRaises(ValueError):
            neo_bytes_mb_text(-1048576)

    def test_rejects_float(self):
        with self.assertRaises(TypeError):
            neo_bytes_mb_text(1.0)

    def test_rejects_bool(self):
        with self.assertRaises(TypeError):
            neo_bytes_mb_text(True)

    def test_rejects_string(self):
        with self.assertRaises(TypeError):
            neo_bytes_mb_text("1024")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_bytes_mb_text(None)

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            neo_bytes_mb_text([1024])

    def test_rejects_half_float(self):
        with self.assertRaises(TypeError):
            neo_bytes_mb_text(0.5)


if __name__ == "__main__":
    unittest.main()
