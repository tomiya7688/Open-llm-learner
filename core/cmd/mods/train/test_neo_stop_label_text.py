import unittest

from neo_stop_label_text import stop_label_text


class StopLabelTextTest(unittest.TestCase):
    # 正常系: 四つのコードがそれぞれの日本語名になることを確認する

    def test_stop_is_complete(self):
        self.assertEqual(stop_label_text("stop"), "完了")

    def test_length_is_length_limit(self):
        self.assertEqual(stop_label_text("length"), "長さの上限")

    def test_error_is_error(self):
        self.assertEqual(stop_label_text("error"), "エラー")

    def test_user_is_user_stopped(self):
        self.assertEqual(stop_label_text("user"), "ユーザーが停止")

    def test_labels_are_distinct(self):
        labels = [stop_label_text(c) for c in ("stop", "length", "error", "user")]
        self.assertEqual(len(set(labels)), 4)

    def test_returns_str(self):
        self.assertIsInstance(stop_label_text("error"), str)

    def test_returns_same_label_on_repeat_call(self):
        self.assertEqual(stop_label_text("user"), stop_label_text("user"))

    def test_all_codes_are_accepted_without_error(self):
        for code in ("stop", "length", "error", "user"):
            self.assertTrue(stop_label_text(code))

    # 拒否系: 未知のコードは ValueError、型違いは TypeError になることを確認する

    def test_rejects_unknown_code(self):
        with self.assertRaises(ValueError):
            stop_label_text("timeout")

    def test_rejects_uppercase_code(self):
        with self.assertRaises(ValueError):
            stop_label_text("STOP")

    def test_rejects_capitalized_code(self):
        with self.assertRaises(ValueError):
            stop_label_text("Stop")

    def test_rejects_empty_code(self):
        with self.assertRaises(ValueError):
            stop_label_text("")

    def test_rejects_code_with_space(self):
        with self.assertRaises(ValueError):
            stop_label_text(" stop")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            stop_label_text(None)

    def test_rejects_int(self):
        with self.assertRaises(TypeError):
            stop_label_text(1)

    def test_rejects_bytes(self):
        with self.assertRaises(TypeError):
            stop_label_text(b"stop")


if __name__ == "__main__":
    unittest.main()
