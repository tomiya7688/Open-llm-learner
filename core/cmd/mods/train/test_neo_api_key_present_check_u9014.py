import unittest

from neo_api_key_present_check_u9014 import neo_api_key_present_check_u9014


class NeoApiKeyPresentCheckTest(unittest.TestCase):
    # 正常系: 空でないキーは ok で、戻り値にキーの値は入らない

    def test_accepts_present_key_without_echoing_value(self):
        result = neo_api_key_present_check_u9014("secret-value")
        self.assertEqual(result, {"ok": True, "problems": []})
        self.assertNotIn("secret-value", str(result))

    # 範囲境界: 1 字のキーは ok、空文字は未設定

    def test_length_boundary(self):
        self.assertTrue(neo_api_key_present_check_u9014("k")["ok"])
        self.assertEqual(neo_api_key_present_check_u9014("")["problems"], ["API キーが未設定"])

    # 拒否系: 型違い（bool を含む）は TypeError

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_api_key_present_check_u9014(True)
        with self.assertRaises(TypeError):
            neo_api_key_present_check_u9014(None)


if __name__ == "__main__":
    unittest.main()
