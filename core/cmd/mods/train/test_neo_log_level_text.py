import unittest

from neo_log_level_text import log_level_text


class LogLevelTextTest(unittest.TestCase):
    # 正常系: 4 種の段階がそれぞれの表示名になることを確認する

    def test_debug_text(self):
        self.assertEqual(log_level_text("debug"), "デバッグ")

    def test_info_text(self):
        self.assertEqual(log_level_text("info"), "情報")

    def test_warn_text(self):
        self.assertEqual(log_level_text("warn"), "警告")

    def test_error_text(self):
        self.assertEqual(log_level_text("error"), "エラー")

    def test_returns_str_type(self):
        self.assertIsInstance(log_level_text("info"), str)

    def test_repeated_call_is_stable(self):
        self.assertEqual(log_level_text("warn"), log_level_text("warn"))

    def test_all_levels_are_distinct(self):
        texts = {log_level_text(v) for v in ("debug", "info", "warn", "error")}
        self.assertEqual(len(texts), 4)

    def test_error_text_is_not_warn_text(self):
        self.assertNotEqual(log_level_text("error"), log_level_text("warn"))

    # 異常系: 未知の段階は ValueError、型違いは TypeError を確認する

    def test_uppercase_is_value_error(self):
        with self.assertRaises(ValueError):
            log_level_text("DEBUG")

    def test_alias_is_value_error(self):
        with self.assertRaises(ValueError):
            log_level_text("warning")

    def test_empty_is_value_error(self):
        with self.assertRaises(ValueError):
            log_level_text("")

    def test_unknown_word_is_value_error(self):
        with self.assertRaises(ValueError):
            log_level_text("trace")

    def test_surrounding_space_is_value_error(self):
        with self.assertRaises(ValueError):
            log_level_text(" info")

    def test_none_is_type_error(self):
        with self.assertRaises(TypeError):
            log_level_text(None)

    def test_int_is_type_error(self):
        with self.assertRaises(TypeError):
            log_level_text(1)

    def test_bytes_is_type_error(self):
        with self.assertRaises(TypeError):
            log_level_text(b"info")


if __name__ == "__main__":
    unittest.main()
