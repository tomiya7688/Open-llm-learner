import unittest

from neo_run_status_text import neo_run_status_text


class NeoRunStatusTextTest(unittest.TestCase):
    # 正常系: 5 種の状態の表示名を確認する

    def test_queued_is_waiting(self):
        self.assertEqual(neo_run_status_text("queued"), "待機中")

    def test_running_is_running(self):
        self.assertEqual(neo_run_status_text("running"), "実行中")

    def test_paused_is_paused(self):
        self.assertEqual(neo_run_status_text("paused"), "一時停止")

    def test_done_is_done(self):
        self.assertEqual(neo_run_status_text("done"), "完了")

    def test_failed_is_failed(self):
        self.assertEqual(neo_run_status_text("failed"), "失敗")

    def test_returns_str(self):
        self.assertIsInstance(neo_run_status_text("done"), str)

    def test_five_statuses_give_five_labels(self):
        labels = {neo_run_status_text(s) for s in ["queued", "running", "paused", "done", "failed"]}
        self.assertEqual(len(labels), 5)

    def test_same_input_gives_same_output(self):
        self.assertEqual(neo_run_status_text("running"), neo_run_status_text("running"))

    # 拒否系: 未知の値と型違いを確認する

    def test_unknown_status_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_run_status_text("cancelled")

    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_run_status_text("")

    def test_uppercase_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_run_status_text("DONE")

    def test_capitalized_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_run_status_text("Running")

    def test_whitespace_raises_value_error(self):
        with self.assertRaises(ValueError):
            neo_run_status_text(" done")

    def test_none_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_run_status_text(None)

    def test_bytes_raises_type_error(self):
        with self.assertRaises(TypeError):
            neo_run_status_text(b"done")

    def test_bool_and_int_raise_type_error(self):
        with self.assertRaises(TypeError):
            neo_run_status_text(True)
        with self.assertRaises(TypeError):
            neo_run_status_text(1)


if __name__ == "__main__":
    unittest.main()
