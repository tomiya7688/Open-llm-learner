"""neo_retry_delay_text の試験。正常系と拒否系を確かめる。"""

import unittest

from neo_retry_delay_text import retry_delay_text


class TestRetryDelayText(unittest.TestCase):
    # 正常系: 0 回目は 1 秒
    def test_attempt_zero_is_one_second(self):
        self.assertEqual(retry_delay_text(0), "1 秒後に再試行")

    # 正常系: 1 回目は 2 秒
    def test_attempt_one_is_two_seconds(self):
        self.assertEqual(retry_delay_text(1), "2 秒後に再試行")

    # 正常系: 2 回目は 4 秒
    def test_attempt_two_is_four_seconds(self):
        self.assertEqual(retry_delay_text(2), "4 秒後に再試行")

    # 正常系: 3 回目は 8 秒
    def test_attempt_three_is_eight_seconds(self):
        self.assertEqual(retry_delay_text(3), "8 秒後に再試行")

    # 正常系: 4 回目は 16 秒
    def test_attempt_four_is_sixteen_seconds(self):
        self.assertEqual(retry_delay_text(4), "16 秒後に再試行")

    # 正常系: 10 回目は 1024 秒
    def test_attempt_ten_is_1024(self):
        self.assertEqual(retry_delay_text(10), "1024 秒後に再試行")

    # 正常系: 待ち秒は前回の 2 倍になること
    def test_doubles_each_time(self):
        self.assertEqual(retry_delay_text(6), "64 秒後に再試行")
        self.assertEqual(retry_delay_text(7), "128 秒後に再試行")

    # 正常系: 出力は一行の文字列であること
    def test_returns_single_line_str(self):
        result = retry_delay_text(2)
        self.assertIsInstance(result, str)
        self.assertNotIn("\n", result)

    # 拒否系: 負の値は ValueError
    def test_negative_raises_value_error(self):
        with self.assertRaises(ValueError):
            retry_delay_text(-1)

    # 拒否系: bool は TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            retry_delay_text(True)

    # 拒否系: float は TypeError
    def test_float_raises_type_error(self):
        with self.assertRaises(TypeError):
            retry_delay_text(1.0)

    # 拒否系: 文字列は TypeError
    def test_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            retry_delay_text("2")

    # 拒否系: None は TypeError
    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            retry_delay_text(None)

    # 拒否系: list は TypeError
    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            retry_delay_text([1])

    # 拒否系: bytes は TypeError
    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            retry_delay_text(b"1")

    # 拒否系: dict は TypeError
    def test_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            retry_delay_text({"n": 1})


if __name__ == "__main__":
    unittest.main()
