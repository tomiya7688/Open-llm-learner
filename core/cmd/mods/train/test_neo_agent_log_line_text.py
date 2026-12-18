# neo_agent_log_line_text（U9198）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"時刻つきの記録の一行の形、範囲と空の文の拒否、型の検査を試験する"}}
import unittest

from neo_agent_log_line_text import neo_agent_log_line_text


class NeoAgentLogLineTextTest(unittest.TestCase):
    # 正常系: 秒数が時・分・秒の二桁になり文の前に付く

    def test_midnight_is_zero_time(self):
        self.assertEqual(neo_agent_log_line_text(0, "開始"), "00:00:00 開始")

    def test_mixed_time_is_formatted(self):
        # 3723 秒は 1 時間 2 分 3 秒
        self.assertEqual(neo_agent_log_line_text(3723, "完了"), "01:02:03 完了")

    # 境界: 一日の最後の秒と範囲外

    def test_last_second_of_day_is_accepted(self):
        self.assertEqual(neo_agent_log_line_text(86399, "終了"), "23:59:59 終了")

    def test_day_length_is_rejected(self):
        with self.assertRaises(ValueError):
            neo_agent_log_line_text(86400, "次の日")

    def test_negative_seconds_is_rejected(self):
        with self.assertRaises(ValueError):
            neo_agent_log_line_text(-1, "前")

    def test_empty_text_is_rejected(self):
        with self.assertRaises(ValueError):
            neo_agent_log_line_text(0, "")

    def test_blank_text_is_rejected(self):
        with self.assertRaises(ValueError):
            neo_agent_log_line_text(0, "   ")

    # 型エラー: int 以外や bool、str 以外の文は TypeError

    def test_float_seconds_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_log_line_text(1.5, "文")

    def test_bool_seconds_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_log_line_text(True, "文")

    def test_non_str_text_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_agent_log_line_text(0, 42)


if __name__ == "__main__":
    unittest.main()
