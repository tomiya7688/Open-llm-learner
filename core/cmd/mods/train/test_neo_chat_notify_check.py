import unittest

from neo_chat_notify_check import neo_chat_notify_check


class NeoChatNotifyCheckTest(unittest.TestCase):
    # 使える 3 つの設定は ok になることを確かめる
    def test_accepts_known_settings(self):
        for good in ("all", "mentions", "none"):
            with self.subTest(value=good):
                self.assertEqual(neo_chat_notify_check(good), {"ok": True, "problems": []})

    # 使えない文字列は problems に入り ok が False になることを確かめる
    def test_reports_unknown_setting_in_problems(self):
        result = neo_chat_notify_check("some")
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # str 以外は TypeError にすることを確かめる
    def test_rejects_non_str_with_type_error(self):
        for bad in (None, True, {"all": 1}):
            with self.subTest(value=bad):
                with self.assertRaises(TypeError):
                    neo_chat_notify_check(bad)


if __name__ == "__main__":
    unittest.main()
