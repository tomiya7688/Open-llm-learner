"""neo_char_count の試験。正常系と拒否系を確かめる。"""

import unittest

from neo_char_count import count_chars


class TestCountChars(unittest.TestCase):
    # 正常系: 改行と復帰を除いて数えること
    def test_excludes_newlines_and_carriage_returns(self):
        self.assertEqual(count_chars("ab\ncd\r\nef"), 6)

    # 正常系: 空文字は 0、空白や記号は 1 文字として数えること
    def test_empty_and_spaces(self):
        self.assertEqual(count_chars(""), 0)
        self.assertEqual(count_chars(" !\t"), 3)

    # 拒否系: 非 str は TypeError
    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            count_chars(123)

    # 拒否系: bool も str ではないので TypeError
    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            count_chars(True)


if __name__ == "__main__":
    unittest.main()
