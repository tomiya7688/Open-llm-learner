import unittest

from neo_chat_code_fence_check import neo_chat_code_fence_check


class TestNeoChatCodeFenceCheck(unittest.TestCase):
    def test_zero_is_ok(self):
        self.assertEqual(neo_chat_code_fence_check(0), {"ok": True, "problems": []})

    def test_even_is_ok(self):
        self.assertEqual(neo_chat_code_fence_check(2), {"ok": True, "problems": []})
        self.assertEqual(neo_chat_code_fence_check(4), {"ok": True, "problems": []})

    def test_odd_reports_unclosed(self):
        self.assertEqual(
            neo_chat_code_fence_check(1),
            {"ok": False, "problems": ["コードブロックが閉じていない"]},
        )
        self.assertFalse(neo_chat_code_fence_check(3)["ok"])

    def test_negative_is_value_error(self):
        with self.assertRaises(ValueError):
            neo_chat_code_fence_check(-2)

    def test_type_error(self):
        with self.assertRaises(TypeError):
            neo_chat_code_fence_check("2")
        with self.assertRaises(TypeError):
            neo_chat_code_fence_check(2.0)
        with self.assertRaises(TypeError):
            neo_chat_code_fence_check(True)


if __name__ == "__main__":
    unittest.main()
