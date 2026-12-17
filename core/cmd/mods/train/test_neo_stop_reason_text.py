import unittest

from neo_stop_reason_text import STOP_REASON_TEXTS, stop_reason_text


class StopReasonTextTest(unittest.TestCase):
    # 正常系: 3 種類の停止理由がそれぞれの表示になることを確認する

    def test_eos_is_end_marker(self):
        self.assertEqual(stop_reason_text("eos"), "終了記号で停止")

    def test_length_is_limit(self):
        self.assertEqual(stop_reason_text("length"), "上限で停止")

    def test_stop_is_stop_string(self):
        self.assertEqual(stop_reason_text("stop"), "停止文字列で停止")

    def test_table_has_exactly_three_reasons(self):
        self.assertEqual(sorted(STOP_REASON_TEXTS), ["eos", "length", "stop"])

    # 境界値: 表にない値は例外にせず「不明」になることを確認する

    def test_unknown_reason_returns_unknown_text(self):
        self.assertEqual(stop_reason_text("error"), "不明")

    def test_empty_string_returns_unknown_text(self):
        self.assertEqual(stop_reason_text(""), "不明")

    def test_match_is_case_sensitive(self):
        self.assertEqual(stop_reason_text("EOS"), "不明")
        self.assertEqual(stop_reason_text(" stop"), "不明")

    # 型エラー: None・数値・bytes は TypeError になることを確認する

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            stop_reason_text(None)

    def test_non_string_raises_type_error(self):
        with self.assertRaises(TypeError):
            stop_reason_text(1)
        with self.assertRaises(TypeError):
            stop_reason_text(b"eos")


if __name__ == "__main__":
    unittest.main()
