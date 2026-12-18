import unittest

from neo_run_state_label import neo_run_state_label


class NeoRunStateLabelTest(unittest.TestCase):
    # 正常系: 三つの実行状態の表示名を確認する

    def test_running_label(self):
        self.assertEqual(neo_run_state_label("running"), "実行中")

    def test_paused_label(self):
        self.assertEqual(neo_run_state_label("paused"), "一時停止")

    def test_stopped_label(self):
        self.assertEqual(neo_run_state_label("stopped"), "停止")

    def test_labels_are_distinct(self):
        labels = {neo_run_state_label(s) for s in ("running", "paused", "stopped")}
        self.assertEqual(len(labels), 3)

    def test_returns_str(self):
        self.assertIsInstance(neo_run_state_label("running"), str)

    def test_same_input_same_output(self):
        self.assertEqual(neo_run_state_label("paused"), neo_run_state_label("paused"))

    def test_running_is_not_stopped(self):
        self.assertNotEqual(neo_run_state_label("running"), neo_run_state_label("stopped"))

    def test_paused_is_not_running(self):
        self.assertNotEqual(neo_run_state_label("paused"), neo_run_state_label("running"))

    # 異常系: 未知の値と型違いを確認する

    def test_rejects_uppercase(self):
        with self.assertRaises(ValueError):
            neo_run_state_label("RUNNING")

    def test_rejects_empty_string(self):
        with self.assertRaises(ValueError):
            neo_run_state_label("")

    def test_rejects_unknown_state(self):
        with self.assertRaises(ValueError):
            neo_run_state_label("sleeping")

    def test_rejects_surrounding_space(self):
        with self.assertRaises(ValueError):
            neo_run_state_label("stopped ")

    def test_rejects_none(self):
        with self.assertRaises(TypeError):
            neo_run_state_label(None)

    def test_rejects_int(self):
        with self.assertRaises(TypeError):
            neo_run_state_label(0)

    def test_rejects_bytes(self):
        with self.assertRaises(TypeError):
            neo_run_state_label(b"running")

    def test_rejects_list(self):
        with self.assertRaises(TypeError):
            neo_run_state_label(["running"])


if __name__ == "__main__":
    unittest.main()
