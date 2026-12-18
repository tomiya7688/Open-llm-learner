import unittest

from neo_length_bucket_text import neo_length_bucket_text


# 正常系と異常系の試験をまとめる
class NeoLengthBucketTextTest(unittest.TestCase):
    # 0 は「短い」になる
    def test_zero_is_short(self):
        self.assertEqual(neo_length_bucket_text(0), "短い")

    # 49 は「短い」の上端になる
    def test_forty_nine_is_short(self):
        self.assertEqual(neo_length_bucket_text(49), "短い")

    # 50 は「中くらい」の下端になる
    def test_fifty_is_medium(self):
        self.assertEqual(neo_length_bucket_text(50), "中くらい")

    # 199 は「中くらい」の上端になる
    def test_one_ninety_nine_is_medium(self):
        self.assertEqual(neo_length_bucket_text(199), "中くらい")

    # 200 は「長い」の下端になる
    def test_two_hundred_is_long(self):
        self.assertEqual(neo_length_bucket_text(200), "長い")

    # 大きな値は「長い」になる
    def test_large_is_long(self):
        self.assertEqual(neo_length_bucket_text(10**9), "長い")

    # 中間の値は「中くらい」になる
    def test_middle_is_medium(self):
        self.assertEqual(neo_length_bucket_text(120), "中くらい")

    # 短い値は「短い」になる
    def test_small_is_short(self):
        self.assertEqual(neo_length_bucket_text(10), "短い")

    # 返り値は三つのいずれかである
    def test_result_in_known_set(self):
        for n in (0, 60, 300):
            self.assertIn(neo_length_bucket_text(n), {"短い", "中くらい", "長い"})

    # 1 は「短い」になる
    def test_one_is_short(self):
        self.assertEqual(neo_length_bucket_text(1), "短い")

    # 長さが float なら TypeError
    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_length_bucket_text(10.0)

    # 長さが str なら TypeError
    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_length_bucket_text("10")

    # 長さが bool なら TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_length_bucket_text(True)

    # 長さが None なら TypeError
    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_length_bucket_text(None)

    # 負の長さは ValueError
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_length_bucket_text(-1)

    # 大きな負の値も ValueError
    def test_large_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_length_bucket_text(-200)

    # 長さが list なら TypeError
    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_length_bucket_text([1])

    # 長さが nan の float なら TypeError
    def test_nan_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_length_bucket_text(float("nan"))


if __name__ == "__main__":
    unittest.main()
