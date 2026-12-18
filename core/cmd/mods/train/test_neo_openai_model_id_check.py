import unittest

from neo_openai_model_id_check import neo_openai_model_id_check


class NeoOpenaiModelIdCheckTest(unittest.TestCase):
    # 正常系: 許される文字だけの識別名は ok

    def test_accepts_allowed_characters(self):
        self.assertEqual(neo_openai_model_id_check("gpt-4.1:latest/v2"), {"ok": True, "problems": []})

    # 範囲境界: 1 字と 128 字は ok、129 字と空は形式違い

    def test_length_boundaries(self):
        self.assertTrue(neo_openai_model_id_check("a")["ok"])
        self.assertTrue(neo_openai_model_id_check("a" * 128)["ok"])
        self.assertEqual(neo_openai_model_id_check("a" * 129)["problems"], ["識別名の形式が違う"])
        self.assertEqual(neo_openai_model_id_check("")["problems"], ["識別名の形式が違う"])

    # 拒否系: 許されない文字は形式違い、型違いは TypeError

    def test_rejects_disallowed_characters(self):
        self.assertEqual(neo_openai_model_id_check("model name")["problems"], ["識別名の形式が違う"])
        self.assertFalse(neo_openai_model_id_check("モデル")["ok"])

    def test_rejects_bool_and_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_openai_model_id_check(True)
        with self.assertRaises(TypeError):
            neo_openai_model_id_check(10)


if __name__ == "__main__":
    unittest.main()
