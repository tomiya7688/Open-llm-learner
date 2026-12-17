import unittest

from neo_log_line_text import neo_log_line_text


class NeoLogLineTextTest(unittest.TestCase):
    # 正常系: 角括弧の時刻・レベル・文の並びを確認する

    def test_basic_line(self):
        self.assertEqual(neo_log_line_text("12:00", "info", "開始"), "[12:00] info 開始")

    def test_level_is_kept_as_is(self):
        self.assertEqual(neo_log_line_text("09:30", "warn", "注意"), "[09:30] warn 注意")

    def test_iso_time(self):
        self.assertEqual(
            neo_log_line_text("2026-12-17T10:00:00", "error", "失敗"),
            "[2026-12-17T10:00:00] error 失敗",
        )

    def test_message_with_spaces(self):
        self.assertEqual(neo_log_line_text("01:00", "debug", "a b c"), "[01:00] debug a b c")

    def test_japanese_message(self):
        self.assertEqual(neo_log_line_text("08:00", "info", "保存完了"), "[08:00] info 保存完了")

    def test_message_is_not_trimmed(self):
        self.assertEqual(neo_log_line_text("07:00", "info", " x "), "[07:00] info  x ")

    def test_single_char_parts(self):
        self.assertEqual(neo_log_line_text("t", "d", "m"), "[t] d m")

    def test_no_newline_in_result(self):
        self.assertNotIn("\n", neo_log_line_text("06:00", "info", "一行"))

    # 拒否系: 空の入力と型違いを確認する

    def test_rejects_empty_message(self):
        with self.assertRaises(ValueError):
            neo_log_line_text("12:00", "info", "")

    def test_rejects_whitespace_message(self):
        with self.assertRaises(ValueError):
            neo_log_line_text("12:00", "info", "   ")

    def test_rejects_empty_time(self):
        with self.assertRaises(ValueError):
            neo_log_line_text("", "info", "文")

    def test_rejects_whitespace_time(self):
        with self.assertRaises(ValueError):
            neo_log_line_text(" ", "info", "文")

    def test_rejects_int_message(self):
        with self.assertRaises(TypeError):
            neo_log_line_text("12:00", "info", 5)

    def test_rejects_none_time(self):
        with self.assertRaises(TypeError):
            neo_log_line_text(None, "info", "文")

    def test_rejects_int_level(self):
        with self.assertRaises(TypeError):
            neo_log_line_text("12:00", 1, "文")

    def test_rejects_bool_level(self):
        with self.assertRaises(TypeError):
            neo_log_line_text("12:00", True, "文")


if __name__ == "__main__":
    unittest.main()
