import unittest

from neo_api_key_present_check import neo_api_key_present_check


class NeoApiKeyPresentCheckTest(unittest.TestCase):
    # 正常系: 設定済み・未設定・空文字を確認する

    def test_present_key_is_true(self):
        self.assertTrue(neo_api_key_present_check("sk-abcdefgh"))

    def test_none_is_false(self):
        self.assertFalse(neo_api_key_present_check(None))

    def test_empty_string_is_false(self):
        self.assertFalse(neo_api_key_present_check(""))

    # 拒否系: 型違いを確認する

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_api_key_present_check(True)
        with self.assertRaises(TypeError):
            neo_api_key_present_check(123)


if __name__ == "__main__":
    unittest.main()
