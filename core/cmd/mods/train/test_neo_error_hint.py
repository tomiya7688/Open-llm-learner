"""neo_error_hint の試験。正常系と拒否系を確かめる。"""

import unittest

from neo_error_codes import known_error_codes
from neo_error_hint import error_hint


class TestErrorHint(unittest.TestCase):
    # 正常系: 既知の4つの符号すべてに案内が返り、文がそれぞれ異なること
    def test_each_known_code_has_distinct_hint(self):
        hints = [error_hint(code) for code in known_error_codes()]
        self.assertEqual(len(hints), 4)
        self.assertEqual(len(set(hints)), 4)
        for hint in hints:
            self.assertIsInstance(hint, str)
            self.assertTrue(hint)

    # 正常系: 既知の符号で案内が一行（改行を含まない）であること
    def test_hint_is_single_line(self):
        self.assertNotIn("\n", error_hint("layer_rule"))

    # 拒否系: 未知の符号は ValueError
    def test_unknown_code_raises_value_error(self):
        with self.assertRaises(ValueError):
            error_hint("no_such_code")

    # 拒否系: 符号が str でなければ TypeError
    def test_non_str_raises_type_error(self):
        with self.assertRaises(TypeError):
            error_hint(None)


if __name__ == "__main__":
    unittest.main()
