import unittest

from neo_chat_stop_state_check import neo_chat_stop_state_check


class TestNeoChatStopStateCheck(unittest.TestCase):
    # 正常系: 3 つの状態は ok で problems は空
    def test_valid_states_are_ok(self):
        for value in ("idle", "running", "stopping"):
            self.assertEqual(neo_chat_stop_state_check(value), {"ok": True, "problems": []})

    # 境界: 仕様外の値は ok が False で problems に 1 件入る
    def test_invalid_states_report_problem(self):
        for value in ("", "Running", "done"):
            result = neo_chat_stop_state_check(value)
            self.assertFalse(result["ok"])
            self.assertEqual(len(result["problems"]), 1)

    # 型エラー: None・int・bytes は TypeError
    def test_type_errors(self):
        for value in (None, 0, b"idle"):
            with self.assertRaises(TypeError):
                neo_chat_stop_state_check(value)


if __name__ == "__main__":
    unittest.main()
