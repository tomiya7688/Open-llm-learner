import unittest

from neo_chat_mic_state_check import neo_chat_mic_state_check


class NeoChatMicStateCheckTest(unittest.TestCase):
    # 使える 3 つの状態は ok になることを確かめる
    def test_accepts_known_states(self):
        for good in ("off", "listening", "muted"):
            with self.subTest(value=good):
                self.assertEqual(neo_chat_mic_state_check(good), {"ok": True, "problems": []})

    # 使えない文字列は problems に入り ok が False になることを確かめる
    def test_reports_unknown_state_in_problems(self):
        result = neo_chat_mic_state_check("on")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # str 以外は TypeError にすることを確かめる
    def test_rejects_non_str_with_type_error(self):
        for bad in (None, 0, ["muted"]):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    neo_chat_mic_state_check(bad)


if __name__ == "__main__":
    unittest.main()
