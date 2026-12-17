import unittest

from neo_pause_reason_text import neo_pause_reason_text


class NeoPauseReasonTextTest(unittest.TestCase):
    # 正常系: 3 種の理由の表示名を確認する

    def test_user_is_manual_stop(self):
        self.assertEqual(neo_pause_reason_text("user"), "手動で停止")

    def test_schedule_is_out_of_time_window(self):
        self.assertEqual(neo_pause_reason_text("schedule"), "時間帯の外")

    def test_resource_is_short_of_resource(self):
        self.assertEqual(neo_pause_reason_text("resource"), "資源の不足")

    def test_returns_str(self):
        self.assertIsInstance(neo_pause_reason_text("user"), str)

    def test_three_reasons_give_three_labels(self):
        labels = {neo_pause_reason_text(r) for r in ["user", "schedule", "resource"]}
        self.assertEqual(len(labels), 3)

    def test_same_input_gives_same_output(self):
        self.assertEqual(neo_pause_reason_text("schedule"), neo_pause_reason_text("schedule"))

    def test_labels_are_not_empty(self):
        for reason in ["user", "schedule", "resource"]:
            self.assertTrue(neo_pause_reason_text(reason))

    def test_resource_label_length(self):
        self.assertEqual(len(neo_pause_reason_text("resource")), 5)

    # 拒否系: 未知の理由と型違いを確認する

    def test_unknown_reason_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_pause_reason_text("manual")

    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_pause_reason_text("")

    def test_uppercase_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_pause_reason_text("User")

    def test_whitespace_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_pause_reason_text("user ")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_pause_reason_text(None)

    def test_int_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_pause_reason_text(0)

    def test_bool_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_pause_reason_text(True)

    def test_list_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_pause_reason_text(["user"])


if __name__ == "__main__":
    unittest.main()
