import unittest

from neo_chat_system_prompt_check import neo_chat_system_prompt_check


class TestNeoChatSystemPromptCheck(unittest.TestCase):
    # 正常系: 短い指示は ok
    def test_short_prompt_is_ok(self):
        self.assertEqual(neo_chat_system_prompt_check("丁寧に答えてください"), {"ok": True, "problems": []})

    def test_empty_prompt_is_ok(self):
        self.assertTrue(neo_chat_system_prompt_check("")["ok"])

    # 境界: 4000 字ちょうどは ok、4001 字は問題
    def test_exactly_4000_is_ok(self):
        self.assertTrue(neo_chat_system_prompt_check("あ" * 4000)["ok"])

    def test_4001_reports_problem(self):
        self.assertEqual(
            neo_chat_system_prompt_check("あ" * 4001),
            {"ok": False, "problems": ["指示が長すぎる"]},
        )

    # 型エラー: str 以外は TypeError
    def test_none_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_system_prompt_check(None)

    def test_bytes_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_system_prompt_check(b"abc")

    def test_int_rejected(self):
        with self.assertRaises(TypeError):
            neo_chat_system_prompt_check(100)


if __name__ == "__main__":
    unittest.main()
