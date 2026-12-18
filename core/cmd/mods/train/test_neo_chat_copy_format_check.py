# 判断: 純粋関数。副作用なし。
# neo_chat_copy_format_check の試験。外部への通信・I/O は行わない。
import unittest

from neo_chat_copy_format_check import copy_format_check


class CopyFormatCheckTest(unittest.TestCase):
    # 許される三つの形式は ok になり、問題は空になることを確かめる。
    def test_allowed_formats_are_ok(self):
        for value in ("plain", "markdown", "code"):
            with self.subTest(value=value):
                self.assertEqual(copy_format_check(value), {"ok": True, "problems": []})

    # 許されない文字列は例外にせず、problems に一件入ることを確かめる。
    def test_unknown_format_is_reported_in_problems(self):
        for value in ("pdf", "PLAIN", ""):
            with self.subTest(value=value):
                result = copy_format_check(value)
                self.assertFalse(result["ok"])
                self.assertEqual(len(result["problems"]), 1)

    # 検査結果の形が {ok, problems} の二つだけであることを確かめる。
    def test_result_has_only_ok_and_problems(self):
        self.assertEqual(set(copy_format_check("pdf").keys()), {"ok", "problems"})

    # str 以外は TypeError になることを確かめる。
    def test_non_str_raises_type_error(self):
        for value in (None, 1, True):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    copy_format_check(value)


if __name__ == "__main__":
    unittest.main()
