import unittest

from neo_image_prompt_check import neo_image_prompt_check


class NeoImagePromptCheckTest(unittest.TestCase):
    # 正常系: 普通の長さの説明文は ok とする

    def test_normal_prompt_is_ok(self):
        self.assertEqual(neo_image_prompt_check("猫の写真"), {"ok": True, "problems": []})

    # 範囲境界: 空と 1000 字ちょうど、1001 字を確かめる

    def test_empty_prompt_reports_empty(self):
        self.assertEqual(
            neo_image_prompt_check(""),
            {"ok": False, "problems": ["説明が空"]},
        )

    def test_boundary_1000_chars_is_ok(self):
        self.assertTrue(neo_image_prompt_check("a" * 1000)["ok"])

    def test_1001_chars_reports_too_long(self):
        self.assertEqual(
            neo_image_prompt_check("a" * 1001),
            {"ok": False, "problems": ["説明が長すぎる"]},
        )

    # 型エラー: str 以外（bool を含む）は TypeError とする

    def test_rejects_wrong_types(self):
        with self.assertRaises(TypeError):
            neo_image_prompt_check(None)
        with self.assertRaises(TypeError):
            neo_image_prompt_check(False)


if __name__ == "__main__":
    unittest.main()
