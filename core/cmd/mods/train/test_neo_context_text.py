"""neo_context_text の試験。正常系と拒否系を確かめる。"""

import unittest

from neo_context_text import context_line


class TestContextLine(unittest.TestCase):
    # 正常系: 4096 トークンは区切りなしの表示になること
    def test_formats_without_separator(self):
        self.assertEqual(context_line(4096), "文脈 4096 トークン")

    # 正常系: 1 トークンも同じ形式で表示されること
    def test_minimum_value(self):
        self.assertEqual(context_line(1), "文脈 1 トークン")

    # 拒否系: 0 以下は ValueError
    def test_zero_raises_value_error(self):
        with self.assertRaises(ValueError):
            context_line(0)

    # 拒否系: bool と非 int は TypeError
    def test_bool_and_non_int_raise_type_error(self):
        with self.assertRaises(TypeError):
            context_line(True)
        with self.assertRaises(TypeError):
            context_line(4096.0)


if __name__ == "__main__":
    unittest.main()
